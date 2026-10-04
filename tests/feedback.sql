-- Run explicitly against the linked database. All fixtures roll back.
begin;
do $$
declare
  entry_id uuid := gen_random_uuid();
  browser text := encode(sha256(gen_random_uuid()::text::bytea), 'hex');
  other_browser text := encode(sha256(gen_random_uuid()::text::bytea), 'hex');
  network text := encode(sha256(gen_random_uuid()::text::bytea), 'hex');
  item jsonb;
  caught boolean;
begin
  assert not has_table_privilege('anon', 'public.mosso_feedback', 'select');
  assert not has_table_privilege('authenticated', 'public.mosso_feedback_votes', 'insert');
  assert not has_function_privilege('anon', 'public.mosso_feedback_vote(uuid,text,text,boolean)', 'execute');
  assert has_function_privilege('service_role', 'public.mosso_feedback_add(uuid,text,text,text,text,text)', 'execute');
  assert (select relrowsecurity from pg_class where oid = 'public.mosso_feedback'::regclass);
  assert (select relrowsecurity from pg_class where oid = 'public.mosso_feedback_votes'::regclass);

  item := public.mosso_feedback_add(entry_id, browser, network, 'comment', 'QA', 'A temporary test');
  assert item->>'message' = 'A temporary test';
  assert item->>'votes' = '0';
  assert not item ? 'browser_hash' and not item ? 'network_hash';
  item := public.mosso_feedback_add(entry_id, browser, network, 'comment', 'QA', 'A temporary test');
  assert (select count(*) from public.mosso_feedback where mosso_feedback.id = entry_id) = 1;
  caught := false;
  begin
    perform public.mosso_feedback_add(entry_id, other_browser, network, 'comment', 'QA', 'A temporary test');
  exception when raise_exception then caught := sqlerrm = 'request_conflict'; end;
  assert caught, 'An ID cannot be reused by another browser';

  item := public.mosso_feedback_vote(entry_id, browser, network, true);
  assert item->>'votes' = '1' and item->>'voted' = 'true';
  item := public.mosso_feedback_vote(entry_id, browser, network, true);
  assert item->>'votes' = '1', 'Repeated upvotes must be idempotent';
  item := public.mosso_feedback_item(entry_id, other_browser);
  assert item->>'voted' = 'false';
  item := public.mosso_feedback_vote(entry_id, other_browser, network, true);
  assert item->>'votes' = '2';
  item := public.mosso_feedback_vote(entry_id, browser, network, false);
  assert item->>'votes' = '1' and item->>'voted' = 'false';
  item := public.mosso_feedback_vote(entry_id, browser, network, false);
  assert item->>'votes' = '1', 'Removing a vote twice must be idempotent';

  item := public.mosso_feedback_list(browser, 'comment', 'newest', 0, 1);
  assert jsonb_array_length(item->'items') = 1;
  assert (item->'items'->0)->>'category' = 'comment';
  for i in 1..4 loop
    perform public.mosso_feedback_add(gen_random_uuid(), browser, network, 'piece', 'QA', 'Another temporary test');
  end loop;
  item := public.mosso_feedback_list(browser, 'piece', 'newest', 0, 2);
  assert jsonb_array_length(item->'items') = 2 and item->>'has_more' = 'true';
  assert (item->'items'->0)->>'id' <> (public.mosso_feedback_list(browser, 'piece', 'newest', 2, 2)->'items'->0)->>'id';
  caught := false;
  begin
    perform public.mosso_feedback_add(gen_random_uuid(), browser, network, 'comment', 'QA', 'One too many');
  exception when raise_exception then caught := sqlerrm = 'rate_limited'; end;
  assert caught, 'The sixth note within an hour must be limited';

  update public.mosso_feedback f set visible = false where f.id = entry_id;
  assert public.mosso_feedback_item(entry_id, browser) is null;
  caught := false;
  begin
    perform public.mosso_feedback_vote(entry_id, browser, network, true);
  exception when raise_exception then caught := sqlerrm = 'not_found'; end;
  assert caught, 'Hidden entries cannot receive votes';
end;
$$;
rollback;
