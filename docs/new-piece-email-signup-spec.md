# Mosso: new-piece email signup

Updated 3 October 2026. Implementation and local review complete; Lance authorized the production release through GitHub and Vercel. Check Vercel's deployment state against the release commit rather than treating this document as a deployment receipt.

## Goal

Let visitors subscribe to occasional emails announcing newly released pieces, with a direct route back to listening in Mosso.

## Scope

- Repurpose The Abundance Trap as **Mosso**. Lance explicitly authorized deleting its five subscribers and disconnecting the old sending domain. No paid upgrade.
- Add an inline signup immediately below the homepage piece list in `app/index.html`.
- Add a quieter version below the player on all four `app/pieces/*/index.html` routes, outside the score, transport, and fullscreen element. The Octet page remains the preparation template.
- Publish one welcome email and prepare one reusable announcement template. Send announcements manually for public releases; combine additions released close together.
- Defer end-of-performance prompts, popups, referral rewards, playlists, accounts, and automated release emails.

## Signup behavior and copy

**Single opt-in is required.** One successful submission subscribes the visitor immediately. Disable double opt-in at both publication and form levels. No confirmation email, verification link, or additional signup step.

Collect only an email address. Keep submission and feedback on the current page.

| Element | Copy |
| --- | --- |
| Heading | More music is on the way. |
| Description | Get an email when new pieces are ready to watch and hear. |
| Email placeholder | Enter your email |
| Button | Keep me posted |
| Submitting | Signing you up… |
| Success | You're in. I'll email you when new pieces are ready. |

Beehiiv supplies email validation, bot protection, submitting state, and success feedback. Default validation/error wording remains provider-controlled. Repeated submissions must not create duplicate contacts. No welcome-email sequence beyond the single welcome message.

No additional supporting sentence or “Form not loading?” link. Beehiiv omits its iframe on later visits after a successful signup. Shared `app/signup.css` hides the entire signup section when the iframe is absent, including during initial loading or a failed configuration request. A successful inline submission shows beehiiv's toast; the section disappears on subsequent page loads. No additional script or storage is needed.

## Appearance

Match `app/theme.css` and existing controls:

- Page-dark card with white text, a complete 1px mint border (`#A5D6C5`), and 14px rounded corners. The card has no contrasting fill.
- White email field, dark input text, readable grey-green placeholder (`#596E62`), and `#6D8377` input border.
- Mint button (`#A5D6C5`, matching the existing site accent) with black, semibold text.
- Homepage: two balanced columns, copy left and form right, stacked below 760px. Player: centered 720px card with 28px padding and the form filling its inner width. Phone padding is 24px by 20px.
- Field and button stacked at all widths. This departs from the original desktop-inline proposal because beehiiv's compact layout cramped the button on phones. Provider input uses its email placeholder as the accessible name; feedback is provider-owned.

Use the beehiiv inline embed with surrounding copy in Mosso HTML. Its Helvetica is a close system-font alternative to the site's Avenir. Site CSS cannot style the iframe contents; provider settings supply the matching page background (`#101211`), white input, and mint button. The iframe uses `color-scheme: normal`. Free-plan beehiiv branding remains in emails.

The public embed requires no secret, environment variable, server endpoint, new dependency, subscriber database, or Resend synchronization.

## Announcement email

Both email designs use white backgrounds, dark text (`#202721`), dark green links (`#24634E`), and mint accents (`#A5D6C5`). Retain the required unsubscribe/footer controls; omit “New pieces. Unsubscribe anytime.” from the body.

Both have a small, left-aligned Mosso bloom and dark wordmark near the top of the content, linking to `https://playmosso.com/`. The image displays at about 157px wide, with alt text “Mosso.” Its corrected export includes room after the final “o.” Source: `source/email/mosso-logo.html`; asset: `app/brand/mosso-email-logo.png`, uploaded to beehiiv's media library. The announcement logo follows beehiiv's title/subtitle header and precedes the artwork.

Saved template: **Mosso — new piece announcement**, in the [template library](https://app.beehiiv.com/posts/template-library?tab=my_templates). Replace its Vivaldi example before each release: title/subject, preview, artwork, two sentences about what to notice, movement details, duration, and **Watch & listen** player URL. Subject pattern: **New on Mosso: {composer} — {piece}**. Preview before a separately authorized send; saving a template does not broadcast it.

The [welcome email](https://app.beehiiv.com/settings/publication/emails/welcome_email/edit) is enabled and published. Subject: **You’re on the list. Back to the music.** Preview: **I’ll let you know when new pieces are ready on Mosso.** It thanks the reader, explains what to expect, links to Mosso, and invites piece suggestions by reply. Signed Lance.

## Acceptance checks

- Both placements match Mosso on desktop and at 320–390px widths, without overflow.
- Verify keyboard submission, visible focus, invalid input, loading, failure/retry, and duplicate submission.
- An authorized test signup becomes active in the Mosso publication after one submission, with no confirmation email or pending-confirmation state.
- Playback, seeking, instrument focus, fullscreen, and the information panel remain usable. A failed embed must not block the player.
- Future prepared piece pages retain the signup through the shared template.
- Verify email links and unsubscribe behavior. Run `node app/verify_patterns.mjs` and `node app/verify_runtime.mjs` for player/runtime changes, plus affected preparation checks.

## Handoff references

Live configuration:

- Publication **Mosso**, UUID `3340ae59-bdad-44ce-a3d7-5333a6b116a7`, hosted at `https://playmosso.beehiiv.com`.
- Sender **Lance at Mosso**, `playmosso@mail.beehiiv.com`; replies go to the existing account address.
- [Form builder](https://app.beehiiv.com/subscribe_form_builder/7bcd361d-3b12-4b79-bc29-ffe21901ae16): **Mosso — new pieces**, ID `7bcd361d-3b12-4b79-bc29-ffe21901ae16`.
- Double opt-in off at publication and form levels; custom success message; no redirect. Mosso logo, description, and UTM source configured.
- The single old Abundance Trap post is archived, with its content and reporting retained.

Verification: the authorized live signup became active immediately; repeated submissions retain exactly one subscriber. Lance supplied a screenshot of the delivered welcome email; the subsequent white design is verified in the published provider preview. Browser checks cover invalid input, loading, keyboard success, 320/390px widths, subscriber suppression, playback, seeking, focus, the information panel, and fullscreen. Pattern/runtime checks, nine preparation tests, site packaging, metadata checks, and whitespace checks pass. Evidence is in ignored `scratch/email-signup/`.

An attempted offline simulation did not reliably isolate the provider iframe. Forced service-error/retry behavior and a real unsubscribe round trip remain unverified. Beehiiv owns those behaviors.

The old domain's DNS records were not changed. The separate Abundance Trap site still references this repurposed publication; retiring that old signup integration remains a separate follow-up outside this Mosso release. No credentials were copied into Mosso.

- Code reference: `../the-abundance-trap/src/lib/beehiiv.ts` (relative to this repository root). Its broader signup stack is unnecessary here.
- [beehiiv embedded forms](https://www.beehiiv.com/support/article/12977090590487-creating-an-embedded-subscribe-form)
- [Multiple publications](https://www.beehiiv.com/support/article/14492955390871)
- Follow `AGENTS.md` for implementation, provider changes, test sends, and deployment authorization.
