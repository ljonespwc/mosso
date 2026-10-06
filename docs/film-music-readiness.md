# Film repertoire: source and recording readiness

Updated 5 October 2026. Lance selected five candidates for investigation, supplied the E.T. and Test Drive MusicXML downloads, acquired three lossless recordings, and authorized agent-assisted local preparation of E.T., Test Drive, and Superman. All three have complete-recording local players. Following his artwork selections, the real local homepage at **http://127.0.0.1:8057/** links to `/pieces/superman-march/`, `/pieces/et-flying-theme/`, and `/pieces/test-drive/`. The original study hub remains at **http://127.0.0.1:8062/**. Musical listening acceptance and source-review limits remain open. Lance subsequently authorized the combined commit, push, and production deployment with Jurassic Park’s approved shared layout. Verify the exact production revision before claiming release success.

## Selected artwork and approved presentation

Superman uses C1/B2, E.T. C2/B1, and Test Drive C3/B1. Native WebP exports provide homepage art and player backgrounds; centered 1200 × 630 PNG crops provide image-only share cards. Composer, title, and preview descriptions live in initial HTML metadata, with no text baked into the images. Recipes preserve the selected scenes. Current shared controls/effects and composer/listening panels are included, without changes to the final prepared score, audio, timing, or portrait assets. See [the selection record](../source/film-artwork-study/README.md) and ignored `scratch/film-artwork-integration/` for verification. The later explicit release request supersedes the original local-only visual approval; acquisition/provenance records remain unchanged.

## Current listening checkpoint

### Post-reboot refresh (current)

- **E.T.: `scratch/et-local-v11/`.** Complete 238s recording, 89 bars, 36 instrument rows / 39 staves, and 9,549 runtime notes. Printed conductor references establish separate wind/brass assignments, solos, crossings, and doubling. All 8,437 original sounding records remain traceable, with 639 documented a2 copies and ten corrected piccolo pitches. Twenty source tests and all nine preparation stages pass; engraving has zero warnings. All 38 rendered/audio assets match v10 byte for byte after the shared geometry refactor. Full listening acceptance and complete note-for-note print comparison remain open.
- **Test Drive: `scratch/test-drive-preview-v6/`.** Complete 155.853333s cue, performed source bars 2–71, 7,806 timed notes plus one grace. Four auxiliary chord records become the printed unmeasured trills without invented alternating attacks; 28 erroneous Violin II repeat strokes are removed. Ten source tests and all nine stages pass. Eight grouped parts, omitted guitar/other colours, remaining ornament ambiguity, and listening acceptance remain disclosed limits.
- **Superman: `scratch/superman-local-v4/`.** Complete 294s recording, all 124 printed bars, 35 instrument rows / 37 staves, and 24,636 timed runtime notes. The 35 rows represent 33 printed performer identities, with separate percussion instruments and connected piano/harp staves. All nine stages pass; revision `2baa3b8d44878058`. All 24,764 viewing-event IDs, including grace notation, have rendered noteheads with zero engraving warnings. Nine full-source tests, nine missing-bar tests, ten pulse-adapter tests, and 18 independent pilot comparisons pass. Six acoustic/source-backed anchors repair the opening and final accent; the tied bar-123 fermata has no false attacks. The full conversion, missing-bar patches, and decoder corrections are preserved reproducibly. Complete independent proofreading and full listening acceptance remain open.

Nineteen new transparent portraits and generation provenance are preserved under `source/instrument-miniatures/film/` and `film-prompts.json`. All required portraits are wired into all three players, and their composer/listening panels are refreshed. The hub includes active/resting portrait comparisons. The approved shared height-driven layout now applies to all four film players, with proportional names/portraits, all rows, and the complete play bar. Generation preserves the opt-in and attribution markup. Default background brightness is 15%, unless a visitor saved another level. Browser evidence is in `scratch/film-listening-review/verification.md`.

All 62 shared preparation regression tests pass, including the per-part geometry warp applied only to explicit mixed-meter events and opt-in flagged measured repeats. Fourteen notation tests pass after adding shape-preserving laissez-vibrer export. Existing production runtime and musical assets are unchanged. The earlier table below describes the pre-reboot checkpoint, not the current builds.

### Earlier pre-reboot checkpoint

Open the local review hub at **http://127.0.0.1:8062/**. Its files are in ignored `scratch/film-listening-review/`; it serves only the three review outputs and copied/symlinked assets, not the whole repository. From the project root, run `.venv/bin/python scratch/film-listening-review/serve.py --port 8062 --no-open` if the existing listener is no longer running. The three source READMEs contain rebuild instructions; scratch output is not a committed deliverable.

| Study | Reproducible output | What is ready | What remains |
| --- | --- | --- | --- |
| E.T. Flying Theme | `scratch/et-diagnostic-v4/` | All 89 bars against the complete 238s Berlin Concert recording; 8,910 timed runtime notes; source tuplets and measured repetition checked | Combined wind/brass assignments, full printed-reference fidelity, six portrait types, listening acceptance |
| Test Drive | `scratch/test-drive-preview-v4/` | Complete 155.853333s original soundtrack cue; all 7,811 supplied notes retained, including one grace; performed source bars 2–71 | Eight grouped source parts, omitted guitar, ambiguous ornament/shorthand notation, fifteen portrait types, listening acceptance |
| Superman March | `scratch/superman-audio-proof/` | Actual 294s recording plus checked Flute I/Horn I bars 41–49, with candidate audio timing and source-note highlighting | Full 124-bar/33-player digitization and verified full alignment; this is not a complete player |

Test Drive excludes only six silent opening quarter beats which the recording does not perform. Original MXL and recording are unchanged. The viewing score keeps the original bar numbers, starting with a two-beat pickup in bar 2. The initial automatic alignment was rejected because it compressed the score into less than half the recording. The corrected map reaches the music's ending at about 148.28s and retains its natural decay through 155.85s. Five broad ensemble onset checks have a median error of 22.9ms; they do not verify every instrument or replace listening review. See each source folder's `timing-review.md`.

Both full-recording builds completed all nine preparation stages and their pattern/runtime/dynamics/effects checks. Root browser checks confirmed playback, midpoint seeking, focus toggling, the source disclosures, return navigation, and natural endings returning to Replay (238s and 155.853s). The score is dense at 30–36 source parts; current fit-all presentation is retained. Fullscreen was unavailable in the automated Chrome window, so it is not claimed as visually verified. See `scratch/film-listening-review/verification.md` for the final evidence and limitations.

The offline tooling now preserves supported glissando/arpeggio/octave notation during retiming, includes acoustic pitches through MIDI 108, omits embedded cover art from audio exports, and allows explicit blank portraits only for disclosed diagnostic parts. Existing player runtime and musical assets are unchanged. Automatic Superman recognition failed substantive bar-count/rhythm checks, so raw OMR results were not promoted as music data. Continue from the source READMEs; do not infer missing notes or independent players.

## Recordings acquired and verified, 5 October 2026

Lance completed the retail purchases and downloaded all three lossless recordings to his Desktop, then authorized continued local work on all three. Each file was identified by its actual FLAC content and embedded metadata, decoded completely without error, and copied unchanged to its source folder. On 5 October, after Lance authorized Desktop cleanup, all three Desktop duplicates were moved to the Mac’s Trash after byte-for-byte SHA-256 comparison; the regular-file project masters were rechecked unchanged afterward. These source files remain local and uncommitted.

| Recording | Local master | Exact duration | ISRC |
| --- | --- | --- | --- |
| E.T. Flying Theme, Williams/Berliner | `source/et-flying-theme/recording.flac` | 238.000s | DEN962136117 |
| Superman March, Williams/Berliner | `source/superman-march/recording.flac` | 294.000s | DEN962136108 |
| Test Drive [3m20], original soundtrack | `source/test-drive/recording.flac` | 155.853333s | USQ4E2005806 |

All are stereo 16-bit/44.1 kHz FLAC. The Presto filename lacks an extension but is valid FLAC and identifies the correct cue rather than the demo. Each source folder's `recording-provenance.json` records the original filename, store URL, acquisition date, SHA-256, and FFprobe metadata. Acquisition is complete; score fidelity, independent-player assignments, and full synchronization remain preparation work. Diagnostic source-staff listening builds must identify their limitations and stay separate from accepted library players. No public release is authorized.

### Earlier checkout checkpoint, superseded by the verified acquisitions above

Lance explicitly authorized following the identified leads and acquiring the three recordings. This supersedes the earlier acquire-later boundary for these tracks. It does not request streaming subscriptions or production publication.

Normal Canadian download checkout was prepared in Chrome:

| Recording | Selected store and edition | Format / listed price | Current acquisition state |
| --- | --- | --- | --- |
| Superman March, 4:54 | [Qobuz Canada — Williams/Berliner, The Berlin Concert](https://www.qobuz.com/ca-en/album/john-williams-the-berlin-concert-berliner-philharmoniker-john-williams/vg8kw9uusr2ka), track 8 | CD quality, 16-bit/44.1 kHz; C$1.99 | Added to cart; account sign-in required |
| Flying Theme from E.T., 3:58 | Same album, track 17 | CD quality, 16-bit/44.1 kHz; C$1.99 | Added to cart; account sign-in required |
| Test Drive [3m20], 2:35 | [Presto — VSD00323, 2020 deluxe release of the original soundtrack](https://www.prestomusic.com/classical/products/8862577--how-to-train-your-dragon) | CD quality FLAC/ALAC/WAV; C$1.65 | Exact cue and lossless format confirmed in basket; account sign-in required |

The listed subtotal is **C$5.63**, before any applicable tax. Qobuz's loaded cart count is 2; Presto's basket contains only the 2:35 cue, not the 2:33 demo. Neither store is signed in. The tabs are preserved under the Chrome session “Mosso recordings” pending Lance's sign-in or saved-login instructions. No payment, subscription, or complete audio download has occurred. Screenshots are in ignored `scratch/film-recording-acquisition/`.

After authentication, verify cart contents and totals, complete the authorized ordinary purchases, and download the actual lossless files. Preserve originals, title/performer/edition metadata, source URL, acquisition date, file hashes, and measured durations in the corresponding source folders before alignment. Do not infer successful acquisition from a cart or receipt alone.

## Acquired-file intake, 5 October 2026

The two Desktop `.mxl` files are real compressed MusicXML, not PDFs or links. Originals were preserved unchanged in ignored `scratch/film-repertoire-readiness/intake-et/` and `intake-test-drive/`, alongside extracted XML, inventories, and existing-importer probes. The Desktop Superman PDF matches the previously acquired complete score and parts byte for byte.

| Source | Actual file check | Build readiness |
| --- | --- | --- |
| **E.T. Flying Theme** | All 89 measures, 30 encoded parts, 33 staves, 8,437 notes, and 2,540 rests imported and engraved | [Source package](../source/et-flying-theme/README.md) now handles changing meters and corrects 83 explicitly notated tuplets at ten pinned part/bar locations. Shared player identities, ornaments, and original-orchestration fidelity still need reference checks. |
| **Test Drive, 3m20** | All 71 measures, 36 encoded parts, 38 staves, 7,811 notes (including 1,001 unpitched), and 2,002 rests imported | [Source package](../source/test-drive/README.md) preserves all events and generates four notation proofs. Eight grouped staves remain unresolved; guitar is absent; flute/piccolo chord-and-tremolo encoding needs printed comparison. |
| **Superman March** | Same 143-page PDF, conductor through bar 124 and complete separate parts; image scan | [Checked manual pilot](../source/superman-march/README.md) converts Flute I/Horn I bars 41–49: 117 source-addressed records, local meters, exact shared pulses, tuplets, ties, and horn transposition. It is not a complete editable score or production importer. |

Original MXL SHA-256 values:

- E.T.: `61a1d1f09bfd29be283b3fea0b36125cd558b26475bde960104c63cbd3058650` (155,174 bytes).
- Test Drive: `8e6a2dea5e5526b554c575340b10a25d62e2d90f6843f634815840e9dc44ffa7` (84,842 bytes).

The original intake preceded audio acquisition. All three human recordings are now preserved and verified as described above. The source-only checks below remain useful provenance; the current listening checkpoint supersedes their earlier readiness limits.

### Earlier source-only preparation checkpoint

The original archives now live unchanged under `source/et-flying-theme/` and `source/test-drive/`; Superman's preserved PDF is under `source/superman-march/reference/`. Generated proof output remains ignored under `scratch/`.

E.T.'s changing-meter support is explicitly opted in and verifies each part against declared measure boundaries. Constant-meter recipes retain their existing behavior; simultaneous local/staff meters fail rather than being flattened. Full source-note provenance, pitches, ties, voices, and staves survive normalization. The source-only engraving has known expression/glissando warnings and a metronome glyph issue in its Cairo inspection crop, documented in its README. It is not accepted player artwork yet.

E.T.'s printed opening is available for comparison, but later Scribd pages are gated. Test Drive's exact-title PDF candidate reaches both CAPTCHA and a download quota limit; no reference PDF was obtained. These are unresolved reference gaps, not verified complete orchestral sources. Do not fabricate player assignments or missing instruments to advance preparation.

Superman's final nine-bar proof is `scratch/film-repertoire-readiness/superman-pilot/build-v3/`. Independent flute/horn engravings preserve their written meters and source-page addresses; a separate rational pulse map keeps their bar boundaries and coincident attacks together. This demonstrates the timing basis without flattening the notation. Source comparison corrected the carried A-flat in flute bar 48 and an accent in horn bar 46. Full orchestra digitization, piano/percussion coverage, shared engraving, and production integration remain undone.

Verification: **69 passing tests** — E.T. 9, Beethoven MusicXML 8, Mozart 7, Dvořák 5, alignment 7, notation 7, preparation 10, Test Drive 6, and Superman 10. Notation crops and corrected Superman proofs were visually inspected. The accepted player runtime and existing musical assets are unchanged.

## Current decision: online sources, no inquiries

**Acquisition handoff:** Lance approved up to **C$10 total** for individual E.T. and Test Drive MuseScore purchases and offered to create the accounts and complete purchases himself. No subscriptions are authorized. Chrome tabs were opened for Derek Zhu's E.T. score (MusicXML → Buy → account step), lukepan881's Test Drive (MusicXML → individual purchase prompt), and Scribd account creation reached from the Imperial March page. Creating a Scribd account does not itself establish download access; the document's download still requires an upload or trial. Do not start a trial, subscription, or upload documents on Lance's behalf. No purchase or account submission has been made by the agent.

Lance explicitly rejected sending inquiries and asked us to find MusicXML, native notation files, or complete printed scores online. **Do not contact anyone.** The earlier inquiry drafts are withdrawn. File availability, musical fidelity, recording alignment, and publication permission are separate checks; permission research is not a prerequisite to searching and inspecting sources.

**Superman's complete printed score and parts and the actual E.T./Test Drive MusicXML exports are acquired.** See the current intake results above. Imperial March has an inspectable original concert-score scan online; Back to the Future remains the least certain match. No subscriptions, external messages, or player changes occurred.

| Piece | Actual online source | Verified result | Remaining source work |
| --- | --- | --- | --- |
| **Superman March** | [Musicum PDF](https://www.musicum.net/superman.pdf) | **Downloaded: 143 pages**, conductor bars 1–124, final double bar, and all 33 separate instrumental identities; every part's ending inspected | Checked conversion to MusicXML, then recording match |
| **Flying Theme from E.T.** | [Derek Zhu transcription](https://musescore.com/user/14433131/scores/7068100) | User supplied complete 89-bar, 30-part MusicXML; checked adapter resolves changing meters and rounded tuplets | Resolve shared voices, ornaments, and original-orchestration fidelity |
| **The Imperial March** | [Standalone 19-page conductor scan](https://www.scribd.com/document/393136287/John-Williams-Star-Wars-Imperial-March-Score-Partitura) | Original concert movement III opening inspected; last-page navigation displayed notation; normal Download requires upload or trial | Complete PDF acquisition, all-page/ending audit, then digitization |
| **Test Drive, original 2010 cue 3m20** | [lukepan881 transcription](https://musescore.com/user/31852428/scores/10468993) | User supplied complete 71-bar, 36-part MusicXML; existing parser passes | Verify original cue, missing guitar, ornament encoding, and independent players within grouped staves |
| **Back to the Future: End Credits** | [Daniel de la Rosa Oliva digital score/parts](https://www.sheetmusicplus.com/en/product/back-to-the-future-end-credits-22599016.html) | 211-page orchestral PDF product, **US$80.75**; explicitly an arrangement | Inspect orchestration/ending and match to the original 1985 recording before purchase/conversion |

The user-supplied downloads now confirm actual MusicXML delivery for E.T. and Test Drive, resolving the earlier generic PDF/print purchase-panel ambiguity. The agent made no purchase or subscription. Public availability does not establish public-domain status or permission to publish these contemporary works.

### Acquired Superman source

`scratch/film-repertoire-readiness/online-superman/superman-musicum.pdf`: 24,277,340 bytes; SHA-256 `aa18a134a84b3b63b5fa2a129a1b7aa0472452593c6b8360360f2d872e48d052`. PDF pages 1–2 are cover/instrumentation, 3–31 are the 29 musical conductor pages, and 32–143 are separate parts. Visible identifiers **04490228/04490227** match the official Signature Edition. Nonmusical leaves explain differences from catalogue pagination. All 143 pages rendered successfully; coverage was checked, not every note.

Individual parts are materially clearer than the conductor scan: sampled images are approximately 2480×3500 versus 1200×1600 pixels. They include four independent horns, four trumpets, three trombones, three percussion stations, harp, piano, and five string parts. The current manual trial uses Flute I/Horn I bars 41–49. Inspection of the separate horn part corrects the initial intake assumption: Horn I changes to 4/4 at bar 43, not 35, while Flute I retains 12/8. No automatic full-score conversion success is claimed.

Full page inventory and inspected endings: `scratch/film-repertoire-readiness/superman-online.md`. An additional [BrailleOrch transcription](https://www.brailleorch.org/en/bor304/) was acquired but has a last measure heading of 121 versus the printed 124; it is not interchangeable without reconciliation and does not justify building a new importer now.

### E.T. candidate validation

A complete [University of North Alabama Violin II part](https://go.una.edu/music/Violin-2-ET-Flying-Theme.pdf) was downloaded and both pages inspected through the final bar **89**. Its late landmarks (69 Meno Mosso, 73 Più Mosso, 79 Quickly, 83 Largamente) support Derek Zhu's structure. This is an original reference part, not a complete orchestra source. Its audition markings do not truncate the file.

Derek's 30 listed parts include shared horn/trumpet/trombone staves, so they are not automatically 30 independent players. [Samuel Gilstrap's alternate](https://musescore.com/user/3366796/scores/6680560) has 96 bars and admitted extra reinforcement notes/expanded harp glissandi for synthesized playback; it needs corrections before pairing with a real orchestra. The [22-page printed-score listing](https://www.scribd.com/document/818646166/John-Williams-E-T-Flying-Theme) is a fallback, but its normal download requires enrollment/upload. A [PDFCoffee fallback](https://pdfcoffee.com/john-williams-et-flying-theme-orchestrapdf-3-pdf-free.html) stops at CAPTCHA. No complete file acquired from either. Full evidence: `scratch/film-repertoire-readiness/et-online.md`.

### Imperial March acquisition and exclusions

The inspected standalone Scribd score begins **III. The Imperial March (Darth Vader's Theme), Alla Marcia quarter=112**, with full orchestral woodwinds, brass, percussion, harp, keyboard, and strings. Complete page-by-page/final-bar verification is pending; the reader also has access/ad overlays. A [131-page full-suite listing](https://www.scribd.com/document/447701488/John-Williams-Star-Wars-Suite-Full-Score-Hal-Leonard-pdf) is another source lead. The [PDFCoffee full-suite download](https://pdfcoffee.com/john-williams-star-wars-suite-full-score-hal-leonardpdf-pdf-free.html) reaches CAPTCHA after its normal countdown. No signup, upload, subscription, or CAPTCHA bypass was attempted.

Rejected matches: [Pirotta's University of Malta arrangement](https://www.um.edu.mt/library/oar/handle/123456789/139514) adds saxophones/euphoniums; Fedor Vrtacnik's seven-page suite is a medley; [Israel Apilado's old MuseScore entry](https://musescore.com/user/8049541/scores/2192621) is removed; [Antoine Charpentier's demonstration](https://www.youtube.com/watch?v=PEqlFG7rwgs) has no public download link. DraGIF points to a dead file and SheetMusicDrive returns zero bytes. These do not solve the original-orchestration requirement. Further evidence: `scratch/film-repertoire-readiness/imperial-focused-followup.md`.

### Test Drive and Back to the Future

Test Drive's preferred listing explicitly names **3m20** and predates the 2025 remake. Its grouped 12 horns and six trombones are closer to the original catalogue than [publishscore's 50-part alternate](https://musescore.com/user/15454861/scores/8530463), which also offers MusicXML but has potentially altered playback layers. Both list 71 measures; the preferred export is now acquired and inspected in the intake above. Shared staves must be separated from actual voices, not guessed by pitch order. A subsequent browser check also found the preferred transcriber's explicit note that the electric-guitar part was omitted for lack of a suitable soundfont. Treat it as a candidate needing repair/reference comparison, not a complete note-for-note original.

Back to the Future's digital product is **A0.1303186**, a 211-page score-and-parts arrangement. Its original-recording fidelity is unverified. An [original-cue 14m2 scan lead](https://pdfcoffee.com/14m2-end-credits-back-to-the-future-pdf-free.html) stops at CAPTCHA. A string-derived medley and a Back to the Future III transcription were rejected. Full audit: `scratch/film-repertoire-readiness/other-online.md`.

**Next preparation work:** review the E.T. and Test Drive full-recording studies, resolve their source/independent-player gaps, and continue checked Superman transcription from the documented OMR failure and manual proof. All three exact human recordings are acquired. Imperial March and Back to the Future remain acquisition follow-ups. No outreach is part of this plan.

## Exact source and recording candidates

Prices are catalogue snapshots in their stated currencies; they exclude shipping, taxes, encoding work, and all license fees. Retail availability is not proof of shipping availability in Canada or permission to publish.

| Piece | Official notation located | Human recording identified | Current gap |
| --- | --- | --- | --- |
| **Superman March — John Williams** | John Williams Signature Edition: [HL04490228 full score, US$65](https://www.halleonard.com/product/4490228/superman-march), or [HL04490227 score and parts, US$495](https://www.halleonard.com/product/4490227/superman-march). Full concert march; 32-page score. | Williams / Berliner Philharmoniker, **The Berlin Concert**, DG, “Superman March”, **4:54**. | Exact editable edition; display/composition/master permissions; investigate score's approximate 4:20–4:25 versus recorded 4:54 through actual music, tempo, and concert tail. |
| **The Imperial March — John Williams** | Complete movement III of the Star Wars Suite: [HL04490057 full suite score, US$95](https://www.halleonard.com/product/4490057/star-wars), or [HL04490056 score and parts, US$895](https://www.halleonard.com/product/4490056/star-wars). | Same DG orchestra/album, “The Imperial March”, **3:11**. | Exact editable movement; all permissions; match the concert edition to the recording. |
| **Flying Theme from E.T. — John Williams** | [HL04490420 full score, US$65](https://www.halleonard.com/product/4490420/flying-theme-from-et-the-extra-terrestrial), or [HL04490419 score and parts, US$565](https://www.halleonard.com/product/4490419/flying-theme-from-et-the-extra-terrestrial). Complete concert piece. | Same DG orchestra/album, “Flying Theme”, **3:58**. | Exact editable edition; all permissions; full match beyond the inspected opening. |
| **Back to the Future: End Credits — Alan Silvestri** | [Omni ISBN9780989004732](https://omnimusicpublishing.com/product/alan-silvestri-back-to-the-future-full-orchestral-score/), 239-page full-orchestra score including End Credits. US$75 direct, currently out of stock; [Schott lists the same edition](https://www.schott-music.com/en/back-to-the-future-no779740.html). | [Intrada INT7144, track 24, End Credits, 3:16](https://store.intrada.com/s.nl/it.A/id.9907/.f?category=23410&sc=16). Also [NBCUniversal's own 1985 licensing-catalogue track, 3:20](https://www.nbcuniversalmusic.com/track/7672637), whose exact edit must be confirmed. | Editable source; current master acquisition/clearance; confirm which recording edit matches End Credits. |
| **Test Drive — John Powell, original 2010 film** | [Omni ISBN9781734507928, US$85](https://omnimusicpublishing.com/product/john-powells-how-to-train-your-dragon-full-orchestral-score/), includes Test Drive. [Wise Music's exact cue, orchestrated by John Ashton Thomas](https://www.wisemusicclassical.com/work/60241/How-to-Train-Your-Dragon-Test-Drive--John-Powell/), is available to hire, 2:36. | Original Varèse soundtrack: “Test Drive”, **2:35**, or deluxe **Test Drive [3m20]**. [Label CD](https://craftrecordings.com/products/how-to-train-your-dragon); [lossless deluxe album, VSD00323](https://www.prestomusic.com/classical/products/8862577--how-to-train-your-dragon). | Editable original; composition/notation/master permissions; very large orchestra; actual cue/master audit. Do not substitute the separate 2:33 demo or the 2025 remake. |

The [DG album](https://www.deutschegrammophon.com/en/catalogue/products/the-berlin-concert-john-williams-standard-edition-12559), UPC00028948617104, has a legitimate [16-bit/44.1 kHz lossless retail route](https://www.qobuz.com/us-en/album/john-williams-the-berlin-concert-berliner-philharmoniker-john-williams/vg8kw9uusr2ka). Digital and CD editions number tracks differently: identify by title, performer, edition, duration, and ultimately file hash, not track number alone. No audio was purchased or fully auditioned; professional credits and recording availability do not establish exact score correspondence.

The three Williams choices are complete named concert movements. Test Drive and Back to the Future are complete named film cues. They are not the entire feature-film soundtracks.

### Availability corrections

Hal Leonard's raw HTML contains generic hidden backorder and country-unavailable dialogs. For Superman and Star Wars, actual product availability metadata says in stock; E.T.'s live product page showed an ordinary purchase control without a visible backorder notice. Do not infer current stock from those hidden dialogs. Fulfillment still needs confirmation when ordering.

Omni's Back to the Future stock limitation is real, but the same edition has other legitimate retail sources. The previous shortlist's direct-supplier limitation is not evidence that the score is unobtainable.

Omni describes 239 pages; Schott/Thomann list 253 for the same ISBN. Confirm printing/pagination before ordering rather than assuming the source files and page references are identical.

## Earlier editable-source research (historical, no contact authorized)

[Hal Leonard Connect](https://connect.halleonard.com/) and its [asset metadata documentation](https://haldms.halleonard.com/apidoc/request-response/asset-metadata/) support MusicXML renderings and asset-specific territory permissions. That does **not** establish that these exact three orchestral editions are in its editable catalogue. This earlier inquiry proposal is superseded by Lance's no-contact instruction.

MusicXML need not be the file's original format: a Sibelius, Dorico, Finale, or MuseScore source can be useful after verified export. The earlier suggestion to contact materials administrators is withdrawn.

The initial pass did not secure a full score. The follow-up above supersedes that finding: Superman is acquired and the E.T./Test Drive editable files are now acquired and inspected. The [Star Wars Thematic Corpus](https://arxiv.org/abs/2309.03298) remains insufficient: it contains motifs, not the complete orchestral movement.

An ordinary paid editable-score product may still be unsuitable: [Noteflight's purchasing rules](https://support.noteflight.com/hc/en-us/articles/360020320531-Purchasing-Music-on-Noteflight) do not permit MusicXML/MIDI export of purchased editable copies and restrict adaptation to its editor. Do not buy a subscription assuming it unlocks Mosso's source requirement.

## Historical permission-route notes — not an action queue

These prior research notes are retained for provenance only. **Lance said not to send inquiries; do not contact these organizations.** They are not granted licenses or confirmed worldwide control, and are separate from the current online source search.

| Scope | Route | What to establish |
| --- | --- | --- |
| Three Williams notation editions | [Hal Leonard permissions](https://sl.halleonard.com/) / [Connect](https://connect.halleonard.com/) | Exact editable assets, independent parts, conversion/re-engraving, complete public scrolling notation, and referral for any underlying rights outside its mandate. |
| Superman and Imperial composition | [Warner Chappell licensing FAQ](https://warnerchappell.com/faqs/): `wcsync@warnerchappell.com`, digital questions `wcmdigital@warnerchappell.com` | Current shares and territories, and permission for this synchronized interactive website. Superman's official preview credits Warner-Tamerlane; Imperial primary album credits identify Warner-Tamerlane and Bantha. |
| E.T. composition | [UMPG film/TV/media](https://www.umusicpub.com/us/film-tv-and-media): `umpg.licensing@umusic.com` | Official orchestral sample credits USI B Music Publishing, controlled/administered by Songs of Universal. Confirm current authority and applicable digital use. |
| Three preferred Berlin masters | [DG contact](https://www.deutschegrammophon.com/en/company/contact); [UMG Digital Innovation](https://www.universalmusic.com/digital-innovation/), `lift@umusic.com` | Exact master files, on-demand browser playback and synchronization, and public permission. UMG's advertised innovation license is for qualifying early-stage development/testing; public launch and composition/notation rights are not included by inference. |
| Alternative Superman / Imperial masters | [Silva Masters](https://www.silvamasters.com/contact), USA/Canada `anikke@silvascreenusa.com` | Their City of Prague Philharmonic rerecordings are credible alternatives to investigate. Confirm exact take, original orchestration, complete performance, master grant and publisher approval. No substitute selected. |
| Back to the Future notation | [Omni](https://omnimusicpublishing.com/contact-us/) / [Schott edition](https://www.schott-music.com/en/back-to-the-future-no779740.html) | Editable source, permission for its edition, individual parts and underlying rights referral. |
| Back to the Future composition/master route | [NBCUniversal Music licensing](https://www.nbcuniversalmusic.com/custom-page/1107), `zachary.richmond@nbcuni.com` | Identify the End Credits master and clarify its relationship to catalogue track7672637. Confirm composition/master control and the rights this product needs. Do not assume Universal Pictures and Universal Music Group have the same catalogue authority. |
| Test Drive notation/materials | [Wise licensing](https://www.wisemusicclassical.com/licensing/), `us.licensing@wisemusic.com`; [Omni](https://omnimusicpublishing.com/contact-us/) | Exact original 3m20 source, independent parts, digital/transcription/display permission and any additional composition owner. Concert hire is not a website grant. |
| Test Drive composition/master | [UMPG](https://www.umusicpub.com/us/film-tv-and-media) as a DWA administration lead to confirm; [Concord licensing](https://concord.com/licensing/) for the DreamWorks master released under Varèse/Concord license | Confirm ownership and territory, quote the proposed use, and supply the released master rather than a demo. Neither retailer metadata nor a catalogue entry grants permission. |

The [inquiry drafts are withdrawn](film-music-inquiries.md). None of these organizations has been contacted. No license fee, minimum, turnaround, or willingness to provide an editable file is known.

## Import and presentation consequences

- **Superman:** official sample has 33 independent instrument-part identities, harp and piano grand staves, and an early 4/4 to 12/8 change. Condensed printed winds/brass need verified individual source identities. It is larger than the current 24-part Dvořák example.
- **E.T.:** condensed orchestral staves, harp and piano/celesta grand staves, doubling and mixed percussion stations require inspection in the acquired export. The official opening and complete Violin II reference have been checked; the full orchestra has not been audited.
- **Test Drive:** Wise's exact catalogue lists `2+pic.3.2+cbcl.2+cbn/12.4.4+2btbn.1/timp+7perc/pf/2hp/str; sopilka whistle`. Twelve horns and seven percussion players make this the largest presentation risk. Exact independent voice count, divisi, percussion allocation, and recorded layers need source inspection. Do not merge players or invent source events to fit the current layout.
- **Imperial / Back to the Future:** full editions and complete chosen masters still need inspection. Recognition and a short duration do not prove simple import.
- The maintained MusicXML reader now supports changing meter only with E.T.'s explicit opt-in and checked per-measure boundaries. Simultaneous local/staff meters remain unsupported by that reader. The Four Seasons path remains a checked LilyPond adapter, not arbitrary-score support. Any further extension needs actual-source fixtures.
- Musical data drives effects; retain the human recording, measured-repeat rules, separate players, and deterministic seeking. Some new instrument portraits may be needed after the source roster is fixed. No layout redesign or speculative importer was added.

## What turns a candidate into a local preview

1. Preserve the acquired notation and obtain any missing reference parts through normal online access. Record version, provenance, and hashes; obtain approval before spend. Printed sources need a bounded conversion/proofreading trial. Do not contact anyone.
2. Acquire the chosen human recording through its normal route. Preserve source/use terms, without mistaking availability for publication permission or letting that separate question replace the requested source search.
3. Verify every part and the complete cue's bar order, transpositions, meters, ornaments, beginning, ending, and any recording edits/overdubs. Matching titles or approximate durations are insufficient.
4. Use the existing [preparation workflow](adding-a-piece.md) in an isolated scratch preview, adding only demonstrated source support. Run relevant source/runtime tests and inspect real desktop/fullscreen readability.
5. Listen and review alignment, then seek/replay/focus/reduced-motion/ending behavior. Production promotion remains a separate request.

Research evidence and official public sample images are in ignored `scratch/film-repertoire-readiness/`: `williams.md`, `test-drive.md`, `et.md`, `back-to-the-future.md`, and `common-routes.md`. The links and decisions needed to continue are preserved in this durable document. The application and accepted musical assets remain unchanged.

Initial acquired-file evidence: `scratch/film-repertoire-readiness/intake-et/README.md`, `intake-test-drive/README.md`, and `intake-superman/readiness.md`. These intake snapshots include hashes, structural inventories, initial importer results, and remaining fidelity work; the source-folder READMEs and preparation checkpoint above supersede their initial technical blockers. Shared preparation regression tests passed. JavaScript player runtime tests were not rerun because player code and existing player assets did not change.
