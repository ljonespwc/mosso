-- Apply this file explicitly to the shared SweatReceipts project.
-- Do not run db push: the other applications own the shared migration history.
begin;

create table public.mosso_feedback (
  id uuid primary key,
  category text not null check (category in ('piece', 'feature', 'comment')),
  author text not null check (char_length(author) between 1 and 40),
  message text not null check (char_length(btrim(message)) between 1 and 1000),
  browser_hash text not null check (browser_hash ~ '^[a-f0-9]{64}$'),
  network_hash text not null check (network_hash ~ '^[a-f0-9]{64}$'),
  created_at timestamptz not null default now(),
  visible boolean not null default true
);
create table public.mosso_feedback_votes (
  feedback_id uuid not null references public.mosso_feedback(id) on delete cascade,
  browser_hash text not null check (browser_hash ~ '^[a-f0-9]{64}$'),
  network_hash text not null check (network_hash ~ '^[a-f0-9]{64}$'),
  active boolean not null default true,
  created_at timestamptz not null default now(),
  primary key (feedback_id, browser_hash)
);
create index mosso_feedback_recent on public.mosso_feedback (created_at desc) where visible;
create index mosso_feedback_browser_recent on public.mosso_feedback (browser_hash, created_at);
create index mosso_feedback_network_recent on public.mosso_feedback (network_hash, created_at);
create index mosso_votes_network_recent on public.mosso_feedback_votes (network_hash, created_at);

alter table public.mosso_feedback enable row level security;
alter table public.mosso_feedback_votes enable row level security;
revoke all on public.mosso_feedback, public.mosso_feedback_votes from public, anon, authenticated;
grant select, insert, update, delete on public.mosso_feedback, public.mosso_feedback_votes to service_role;

-- Only this projection is returned to visitors. Browser/network hashes stay private.
create function public.mosso_feedback_item(p_id uuid, p_browser_hash text)
returns jsonb language sql stable security invoker set search_path = '' as $$
  select jsonb_build_object(
    'id', f.id, 'category', f.category, 'author', f.author,
    'message', f.message, 'created_at', f.created_at,
    'votes', (select count(*) from public.mosso_feedback_votes v where v.feedback_id = f.id and v.active),
    'voted', exists(select 1 from public.mosso_feedback_votes v where v.feedback_id = f.id and v.browser_hash = p_browser_hash and v.active)
  ) from public.mosso_feedback f where f.id = p_id and f.visible;
$$;

create function public.mosso_feedback_list(p_browser_hash text, p_category text, p_sort text, p_offset integer, p_limit integer)
returns jsonb language plpgsql stable security invoker set search_path = '' as $$
begin
  if p_browser_hash is null or p_category is null or p_sort is null or p_limit is null or p_offset is null
    or p_category not in ('all', 'piece', 'feature', 'comment') or p_sort not in ('votes', 'newest')
    or p_limit not between 1 and 50 or p_offset not between 0 and 100000 then
    raise exception 'invalid_input' using errcode = '22023';
  end if;
  return jsonb_build_object(
    'items', coalesce((select jsonb_agg(page.item) from (
      select public.mosso_feedback_item(f.id, p_browser_hash) as item
      from public.mosso_feedback f
      where f.visible and (p_category = 'all' or f.category = p_category)
      order by case when p_sort = 'votes' then
        (select count(*) from public.mosso_feedback_votes v where v.feedback_id = f.id and v.active)
      end desc, f.created_at desc, f.id desc
      limit p_limit offset p_offset
    ) page), '[]'::jsonb),
    'has_more', (select count(*) from public.mosso_feedback f where f.visible and (p_category = 'all' or f.category = p_category)) > p_offset + p_limit
  );
end;
$$;

create function public.mosso_feedback_add(p_id uuid, p_browser_hash text, p_network_hash text, p_category text, p_author text, p_message text)
returns jsonb language plpgsql security invoker set search_path = '' as $$
declare existing public.mosso_feedback;
begin
  if p_id is null or p_browser_hash is null or p_network_hash is null or p_category is null or p_author is null or p_message is null then
    raise exception 'invalid_input' using errcode = '22023';
  end if;
  -- Serialize submissions from one network so concurrent requests cannot bypass limits.
  perform pg_advisory_xact_lock(hashtextextended('mosso-post:' || p_network_hash, 0));
  perform pg_advisory_xact_lock(hashtextextended('mosso-browser-post:' || p_browser_hash, 0));
  select * into existing from public.mosso_feedback where id = p_id;
  if found then
    if existing.browser_hash = p_browser_hash and existing.category = p_category
      and existing.author = p_author and existing.message = p_message and existing.visible then
      return public.mosso_feedback_item(p_id, p_browser_hash);
    end if;
    raise exception 'request_conflict' using errcode = 'P0001';
  end if;
  if (select count(*) from public.mosso_feedback where browser_hash = p_browser_hash and created_at > now() - interval '1 hour') >= 5
    or (select count(*) from public.mosso_feedback where network_hash = p_network_hash and created_at > now() - interval '1 hour') >= 20 then
    raise exception 'rate_limited' using errcode = 'P0001';
  end if;
  insert into public.mosso_feedback (id, category, author, message, browser_hash, network_hash)
    values (p_id, p_category, p_author, p_message, p_browser_hash, p_network_hash);
  return public.mosso_feedback_item(p_id, p_browser_hash);
end;
$$;

create function public.mosso_feedback_vote(p_feedback_id uuid, p_browser_hash text, p_network_hash text, p_active boolean)
returns jsonb language plpgsql security invoker set search_path = '' as $$
begin
  if p_feedback_id is null or p_browser_hash is null or p_network_hash is null or p_active is null then
    raise exception 'invalid_input' using errcode = '22023';
  end if;
  perform pg_advisory_xact_lock(hashtextextended('mosso-vote:' || p_network_hash, 0));
  perform 1 from public.mosso_feedback where id = p_feedback_id and visible for update;
  if not found then raise exception 'not_found' using errcode = 'P0001'; end if;
  -- Setting an explicit state makes retried requests safe; the primary key prevents duplicate votes.
  if not exists(select 1 from public.mosso_feedback_votes where feedback_id = p_feedback_id and browser_hash = p_browser_hash) then
    if not p_active then return public.mosso_feedback_item(p_feedback_id, p_browser_hash); end if;
    if (select count(*) from public.mosso_feedback_votes where network_hash = p_network_hash and created_at > now() - interval '1 hour') >= 120 then
      raise exception 'rate_limited' using errcode = 'P0001';
    end if;
  end if;
  insert into public.mosso_feedback_votes (feedback_id, browser_hash, network_hash, active)
    values (p_feedback_id, p_browser_hash, p_network_hash, p_active)
    on conflict (feedback_id, browser_hash) do update set active = excluded.active;
  return public.mosso_feedback_item(p_feedback_id, p_browser_hash);
end;
$$;

revoke all on function public.mosso_feedback_item(uuid, text),
  public.mosso_feedback_list(text, text, text, integer, integer),
  public.mosso_feedback_add(uuid, text, text, text, text, text),
  public.mosso_feedback_vote(uuid, text, text, boolean) from public, anon, authenticated;
grant execute on function public.mosso_feedback_item(uuid, text),
  public.mosso_feedback_list(text, text, text, integer, integer),
  public.mosso_feedback_add(uuid, text, text, text, text, text),
  public.mosso_feedback_vote(uuid, text, text, boolean) to service_role;

notify pgrst, 'reload schema';
commit;
