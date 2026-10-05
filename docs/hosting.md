# Mosso hosting runbook

Lance authorized this setup on 3 October 2026. Product and infrastructure names are **Mosso** / `mosso`; the local `scorelight` folder is retained for workspace continuity.

## Configuration

- Private repository: https://github.com/ljonespwc/mosso
- Vercel project: `mosso`, scope `lances-projects-6d1c03d4` (Lance's projects).
- Production branch: `main`.
- Primary domain: https://playmosso.com; `www.playmosso.com` redirects to it.
- Registrar and DNS provider: GoDaddy. Keep existing nameservers and unrelated DNS records.
- Framework: Other / none. Repository root is the project root.
- Build: `node scripts/build-site.mjs`. Output: `dist`. Install command: empty.
- Feedback runtime variables: `MOSSO_SUPABASE_URL`, `MOSSO_SUPABASE_SERVICE_ROLE_KEY`, and `MOSSO_FEEDBACK_SECRET`, server-only. See [feedback setup](feedback.md). Music stays static; Beehiiv handles newsletter signup separately.
- Deployment mechanism: Vercel's native GitHub integration. No GitHub Actions deployment token or local push hook is needed.

Verified live on 3 October 2026. GitHub push `52614f6` created production deployment `dpl_4yQUSnfZy1MQPYdyZpRpWV4mynmk` with source `git` and status `READY`. Both custom domains are verified with no DNS misconfiguration. Subsequent pushes should be checked independently.

GoDaddy DNS: apex `@` A record `216.150.1.1`; `www` CNAME `a3975752b64fe757.vercel-dns-016.com`. Existing nameservers and other records are unchanged. Vercel provides HTTPS and redirects `www` to the apex with status 308. Project ID: `prj_AZjJxKQsGNzk7rc0e87aRE2qONoT`. Preview deployments keep Vercel authentication protection; the custom production domain is public.

Verification covered all four live routes, byte-for-byte matches for score JSON, energy, backdrop, and foreground assets, and HTTP 206 audio ranges matching local bytes. Private source, tools, and environment paths returned 404. Browser checks confirmed all four players initialize and enter playback, Beethoven/Mozart seek to the final bar, Mozart piano focus works, and Vivaldi loads shared backgrounds. These are hosting smoke checks, not a new full listening or notation review. Local HTTP evidence is in ignored `scratch/hosting/live-http-checks.json`.

## Files and public routes

`app/` is the editable browser app. `api/feedback.js` is the Vercel Node function; it imports `server/feedback.cjs`. These server files are bundled separately, never copied into `dist/`. `source/` preserves original scores, recordings, recipes, and provenance. `scripts/build-site.mjs` copies only browser files into ignored `dist/`; preparation tools, Python servers, reports, docs, source masters, scratch data, and archives are not published.

| Route | Prepared assets |
| --- | --- |
| `/` | Homepage |
| `/feedback/` | Listener feedback board |
| `/api/feedback/` | Node function; shared SweatReceipts database |
| `/pieces/mendelssohn-octet/` | `app/assets/` — Mendelssohn Octet finale |
| `/pieces/beethoven-symphony-5/` | `app/pieces/beethoven-symphony-5/assets/` |
| `/pieces/mozart-piano-concerto-21/` | `app/pieces/mozart-piano-concerto-21/assets/` |
| `/pieces/vivaldi-summer/` | `app/pieces/vivaldi-summer/assets/` — Summer III, original URL retained |
| `/pieces/dvorak-symphony-9/` | Complete New World finale, 24 parts, adjacent `assets/` |
| `/collections/vivaldi-four-seasons/` | Static collection, four seasons and twelve movement links |
| `/pieces/vivaldi-{season}-{movement}/` | Eleven new adjacent `assets/` directories: Spring I–III, Summer I–II, Autumn I–III, Winter I–III |

The old `/player.html`, `/player`, and `/player/` routes have permanent Vercel redirects to the Octet. `app/player.html` also supplies a static-host fallback redirect. Query parameters are retained. Verify the hosted redirects after deployment; local static hosting exercises the HTML fallback.

All sixteen players use the shared runtime and styles in `app/`. Prepared score/audio/artwork are committed. Initial additional assets were copied byte for byte from checked Beethoven v4, Mozart v5, and Vivaldi v7 previews. The eleven new Four Seasons asset sets match the pinned builds in `source/four-seasons-review.json`. Source preparation remains offline; Vercel does not regenerate music or require macOS fonts, Python packages, FFmpeg, or Verovio.

To update a movement, prepare and review a new scratch output using its source README, copy the approved `player/assets/` into its committed asset directory, and update its HTML if the template or credits changed. Keep nested players' shared resource URLs prefixed with `../../`. Preserve complete recordings, attribution, and musical checks. Lance confirmed Mozart distribution clearance on 3 October 2026 and Dvořák recording publication permission on 5 October 2026; original source notes retain their earlier uncertainty.

The Octet retains its existing root `app/assets/` via `data-assets="../../assets/"`; other players default to their adjacent `assets/`. Its nested HTML is the preparation template; independent previews strip its hosted asset override and social metadata.

Static social metadata and the card update/check workflow are documented in [share cards](../source/share-cards/README.md). Every public page has a distinct card and canonical URL, with movement-specific copy.

## Everyday workflow for Codex

1. Read `AGENTS.md`, `README.md`, and `HANDOFF.md`; inspect Git status and the requested change.
2. Make and review the change. Keep investigation output in ignored `scratch/`.
3. Run relevant checks and `node scripts/build-site.mjs`. Check affected browser routes. For player changes, run patterns, runtime, and dynamics checks against each affected `assets/score.json` (dynamics takes the assets directory).
4. Review `git diff --check` and the exact staged files, then commit.
5. When publication is authorized, `git push origin main` triggers production. A local commit alone stays local. Use a `codex/` feature branch for preview work.
6. Verify Vercel is Ready and its Git SHA matches the pushed commit. Check the public domain, affected routes, playback, and HTTP byte-range seeking. A successful push is not proof of a successful deployment.

```sh
git status --short --branch
git remote -v
node app/verify_patterns.mjs
node app/verify_runtime.mjs
node app/verify_dynamics.mjs
node scripts/build-site.mjs
git diff --check
git push origin main
vercel list mosso --scope lances-projects-6d1c03d4
```

For API operations, installed Vercel 48 lacks `api`; use `npx --yes vercel@62.2.0 api ... --scope lances-projects-6d1c03d4`. Use existing CLI authentication; never print or commit tokens. `.vercel/`, `.env*`, and `dist/` are ignored.

`.vercelignore` excludes scratch, archives, sources, and local dependencies from manual CLI uploads. The Git integration is the normal deployment path. `vercel link` may create an ignored local OIDC token file; this is CLI tooling state, not an app environment-variable requirement.

To undo an authorized release, prefer reverting its commit and pushing the revert so Git and production agree. Vercel rollback is available for urgent recovery; reconcile Git afterward. Do not rewrite shared history.
