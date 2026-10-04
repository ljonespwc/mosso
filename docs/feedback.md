# Mosso feedback

The approved board is `/feedback/`, linked beneath the newsletter signup on the homepage and every player. It accepts a piece request, feature request, or comment with one message and an optional name. The first line is the heading; remaining lines are the body. Entries appear immediately. There are no accounts or confirmation emails.

## Connection and release state

Lance authorized sharing the existing **SweatReceipts** Supabase project (`wdfgcnrnmrlthmbnkmga`, us-east-1) on 3 October 2026. Mosso owns only:

- `public.mosso_feedback`: message, category, name, timestamp, visibility, and private browser/network hashes.
- `public.mosso_feedback_votes`: one vote state per note and browser hash.
- Four `mosso_feedback_*` SQL functions used by the server endpoint.

The additive SQL in `supabase/mosso-feedback.sql` has been applied. Existing app tables and migration history were not changed. **Do not run `supabase db push` against this shared project.** The setup file is a one-time creation script; future schema changes need a separate reviewed SQL file.

The local app is connected, and the three production variables are saved in Mosso's Vercel project. Lance authorized the GitHub/Vercel production release on 3 October 2026; pushes to `main` deploy the board. Production and local testing use the same Mosso tables. Do not enter sample content that should not be retained; remove your own test entries afterward.

## Run and verify

Copy `.env.example` to ignored `.env.local` and fill in the server variables:

- `MOSSO_SUPABASE_URL`: the shared project's API URL.
- `MOSSO_SUPABASE_SERVICE_ROLE_KEY`: existing server key, never exposed in `app/` or browser code.
- `MOSSO_FEEDBACK_SECRET`: a stable random secret, at least 32 characters. Changing it changes browser identities and prevents recognizing their earlier votes.

Run `node scripts/serve.mjs --port 8057`, then visit `/feedback/`. The older Python static server does not support the API. The Node server binds to loopback and serves only public app files, with byte-range support for recordings.

Checks:

```sh
node --test tests/feedback-api.test.cjs
node scripts/build-site.mjs
```

`tests/feedback.sql` verifies database permissions, idempotent notes/votes, independent browser votes, hidden notes, and submission limits. It rolls back every fixture. Run it using an authenticated Supabase CLI with the already linked shared project, passing the SQL file's absolute path:

```sh
supabase db query --linked --workdir <linked-project-folder> --file <absolute-path-to-tests/feedback.sql>
```

Before release, use Vercel CLI 62.2.0 or newer for `vercel build --prod` (the older installed CLI does not recognize the project's Node 24 setting). Confirm both `api/feedback.js` and `server/feedback.cjs` are packaged in the function. Push/deployment requires Lance's instruction; adding environment variables alone does not release the code. Previews do not receive the shared database credentials automatically.

## Identity and access

The server sets a random, persistent HttpOnly, SameSite=Lax cookie, Secure in production. HMAC hashes of that cookie and the request's network address are kept in the database; raw cookie IDs and IP addresses are not stored. The cookie lasts one year. Same-browser retries set the desired vote state, so repeating a request never increments a counter twice. A unique database key enforces one vote row per note/browser. Different browsers or clearing cookies create a new identity, an accepted limitation for this board.

Tables have RLS enabled and no direct anonymous/authenticated grants. Only the server role can invoke the functions. The API validates same-origin JSON writes, message/name lengths, categories, and IDs. Public responses contain only the note, date, name, category, vote count, and that browser's vote state. User text renders as text, never HTML.

Limits are five notes per browser per hour, twenty per network per hour, and 120 newly voted notes per network per hour. Database transactions serialize these checks. Changing/removing an existing vote is safe to retry. Lists load 25 notes at a time, with category and sort controls. Refreshing or returning to the tab reloads the list; there is no live subscription service.

## Moderate a note

In the SweatReceipts Supabase Table Editor, open **mosso_feedback** and set **visible** to `false` on the relevant row. This immediately removes it from subsequent public reads and prevents new votes; changing it back restores it. Never edit another app's tables. Vote totals are derived from active rows in **mosso_feedback_votes**, so there is no counter to repair.

No moderation dashboard, extra paid service, signup integration, or notification emails were added.
