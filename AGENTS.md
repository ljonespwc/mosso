# Mosso working agreements

Read `README.md` and `HANDOFF.md` first. The current app is `app/`; the source music is `source/mendelssohn-octet/`. Current priorities are in `docs/next-steps.md`. `archive/` is comparison material, not the working source.

## Scope and approach

- Execute Lance's current request. Do not turn reviews or recommendations into unrequested implementation.
- Prefer the smallest complete solution, clear enough for a solo developer to maintain.
- Reuse existing project patterns. Do not add frameworks, dependencies, services, automation, or speculative architecture without a concrete need in the requested work.
- Preserve user changes and approved results. Verify operational claims against current files/runtime.
- Ask before destructive actions, external sends, spend, production deployment, or changes to live integrations. Ordinary reversible work inside an authorized task can proceed.
- Keep new visual work in the existing browser app. Do not resume the old video-production approach as the runtime.
- Hosting is documented in `docs/hosting.md`. Use Mosso / `mosso` for GitHub and Vercel. A push to `main` deploys production, so treat it as a production action and follow the current request. Never add automatic local Git hooks that push on commit.

## Musical and visual principles

Read `docs/visualization-principles.md` before changing interpretation or animation.

- Preserve original notation and derive the viewing score from it. Every displayed musical event should remain traceable to its source.
- Expand precisely specified repeated-note shorthand across parts. Preserve actual sustained and tied notes; never invent exact attacks for free tremolos or ornaments.
- Drive visible notes and attack effects from the same event and the actual recording's playback position.
- Keep the actual human performance, attribution, and licenses. No synthesized replacement audio.
- Keep continuous right-to-left score motion, aligned lanes, readable notation, and compact fixed instrument portraits.
- The accepted presentation combines V9 with dynamics, filaments, and the ensemble burst selected on 5 October 2026. Filaments follow real attacks; weave and the older repeat charges/releases are removed; rare broad bursts replace selected ensemble arrivals. Entrances, directional runs, held-note halos, and other ensemble accents remain. See `docs/visual-effects.md`.
- The accepted burst may cross the score behind its notation, clears within 0.85 seconds, and stays outside instrument portraits. Focus suppresses it and restores lane-local ensemble accents.
- Weave, the earlier Ensemble sculpture, Materials, Stillness, and Imprint were rejected or superseded. The earlier texture, theme-handoff, and phrase-arc experiment is also archived. Do not resume these experiments without a new request.
- Effects must remain deterministic when seeking, honor focus and reduced motion, and avoid invented releases at an unconfirmed excerpt boundary.
- Focus is visual only: the selected row stays bright, other rows dim and stop emitting effects, and full-ensemble audio continues. Do not resume separation or a proposed multitrack piece without a new request.

## Scalability and verification

- Derive behavior from part lists and musical data, not fixed instrument counts or hard-coded bars.
- Keep per-frame work bounded; reuse buffers, indexed lookups, and bounded caches.
- Run `node app/verify_patterns.mjs` and `node app/verify_runtime.mjs` for relevant runtime changes. Source interpretation checks are in `source/mendelssohn-octet/test_interpretation.py`.
- Verify affected UI paths in a browser. Preserve meaningful source and visual regression coverage.
- Treat the 12–15-part long-timeline benchmarks as synthetic workload evidence, not proof of arbitrary-score ingestion or real long-recording playback.
- Theme and phrase interpretation must be supported by reliable evidence; missing annotations should degrade gracefully.

Historical scripts and reports may contain old absolute paths. Do not revive them as active production dependencies. New commands and docs should use project-relative paths and keep generated files in ignored scratch/cache locations.
