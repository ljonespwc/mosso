# Mosso: new-piece email signup

3 October 2026. Agreed direction; implementation is a separate task.

## Goal

Let visitors subscribe to occasional emails announcing newly released pieces, with a direct route back to listening in Mosso.

## Scope

- Create a separate **Mosso** publication in the existing beehiiv account. Keep The Abundance Trap publication and its subscribers separate.
- Add an inline signup immediately below the homepage piece list in `app/index.html`.
- Add a quieter version below the player in `app/player.html`, outside the score and transport. It must not interrupt playback or occupy fullscreen score space.
- Prepare one reusable announcement email. Send manually for public releases; combine additions released close together.
- Defer end-of-performance prompts, popups, referral rewards, playlists, accounts, and automated release emails.

## Signup behavior and copy

**Single opt-in is required.** One successful submission subscribes the visitor immediately. Disable double opt-in at both publication and form levels. No confirmation email, verification link, or additional signup step.

Collect only an email address. Keep submission and feedback on the current page.

| Element | Copy |
| --- | --- |
| Heading | More music is on the way. |
| Description | Get an email when new pieces are ready to watch and hear. |
| Field label | Email address |
| Button | Keep me posted |
| Supporting text | New pieces. Unsubscribe anytime. |
| Submitting | Signing you up… |
| Success | You're in. I'll email you when new pieces are ready. |
| Invalid email | Please enter a valid email address. |
| Service error | Couldn't sign you up. Please try again. |

Validate email addresses and retain beehiiv's built-in bot protection. Show success only after provider acceptance; preserve the address on failure. Repeated submissions must not create duplicate contacts. No welcome-email sequence.

## Appearance

Match `app/theme.css` and existing controls:

- Avenir-based `--ui-font`, off-white `--text`, and muted supporting text.
- Dark or transparent background; subtle `--line` borders.
- Mint `--accent` button with `--on-accent` text and existing hover/focus treatment.
- Match spacing, control heights, and corner radii; keep the player version quieter.
- Field and button side by side on desktop, stacked on mobile. Include accessible labels and status messages.

Prefer a compact beehiiv inline embed using its styling controls, with surrounding copy in Mosso HTML. Avoid a contrasting provider panel or promotional content. Site CSS cannot be assumed to style a provider iframe. Document any unavoidable branding; no paid upgrade without approval.

If the embed cannot closely match Mosso or support single-step signup, use a custom form and one small server endpoint calling beehiiv. Keep credentials server-side. No new framework, subscriber database, or Resend synchronization.

## Announcement email

Use Mosso branding and a verified sending identity. Subject: **New on Mosso: {composer} — {piece}**. Include one image, two sentences about what to notice, duration, a **Watch & listen** button linking to the public player, and beehiiv's unsubscribe link.

## Acceptance checks

- Both placements match Mosso on desktop and at 320–390px widths, without overflow.
- Verify keyboard submission, visible focus, invalid input, loading, failure/retry, and duplicate submission.
- An authorized test signup becomes active in the Mosso publication after one submission, with no confirmation email or pending-confirmation state.
- Playback, seeking, instrument focus, fullscreen, and the information panel remain usable. A failed embed must not block the player.
- Future prepared piece pages retain the signup through the shared template.
- Verify email links and unsubscribe behavior. Run `node app/verify_patterns.mjs` and `node app/verify_runtime.mjs` for player/runtime changes, plus affected preparation checks.

## Handoff references

Earlier investigation confirmed The Abundance Trap's live beehiiv setup. Billing was not verified. Recheck access and settings before configuration.

- Code reference: `../the-abundance-trap/src/lib/beehiiv.ts` (relative to this repository root). Its broader signup stack is unnecessary here.
- [beehiiv embedded forms](https://www.beehiiv.com/support/article/12977090590487-creating-an-embedded-subscribe-form)
- [Multiple publications](https://www.beehiiv.com/support/article/14492955390871)
- Follow `AGENTS.md` for implementation, provider changes, test sends, and deployment authorization.
