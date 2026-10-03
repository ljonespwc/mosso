# Complete the existing works

Updated 3 October 2026. This is the canonical movement checklist for the next repertoire sessions.

**Lance's direction:** finish the works already started before adding more symphonies, concertos, or other compositions with only one movement available. Moonlight Sonata, Symphonie fantastique, and other new-work candidates are deferred unless Lance changes that priority.

For Vivaldi, this plan treats the existing Four Seasons selection as the **entire four-concerto cycle**. Completing Summer is the first, smaller milestone; completing Summer alone does not complete The Four Seasons.

## Progress at a glance

| Existing work or collection | Complete movements built | Missing movements | Full target |
| --- | ---: | ---: | ---: |
| Mendelssohn: Octet in E-flat major, Op. 20 | 1 | 3 | 4 |
| Beethoven: Symphony No. 5 in C minor, Op. 67 | 1 | 3 | 4 |
| Mozart: Piano Concerto No. 21 in C major, K. 467 | 1 | 2 | 3 |
| Vivaldi: The Four Seasons, Op. 8, Nos. 1–4 | 1 | 11 | 12 |
| **Total** | **4** | **19** | **23** |

Within the Vivaldi total, Summer has **one of three movements built, with two missing**. The other nine missing movements belong to Spring, Autumn, and Winter. They are not additional items beyond the 19 above.

A checked box below means a **complete movement has been built**, not that its timing, edition, or release status has been accepted. Mendelssohn's finale is the accepted baseline. Beethoven I, Mozart II, and Summer III are built for review. “Preview” has meant development status, never shortened musical content. Durations refer to our selected recordings, not a fixed duration prescribed by the composition.

## Mendelssohn: Octet in E-flat major, Op. 20

- [ ] I. Allegro moderato ma con fuoco — missing.
- [ ] II. Andante — missing.
- [ ] III. Scherzo: Allegro leggierissimo — missing.
- [x] IV. Presto — built, **6:17**; accepted baseline.

Existing recipe: [complete finale](../source/mendelssohn-octet/finale/recipe.json). Current prepared score: `app/assets/score.json`. Preserve the eight independent string parts and the accepted performance while sourcing the remaining movements. Prefer the same ensemble/performance cycle where suitable material is available; that availability has not been established here.

Movement reference: [IMSLP's Octet catalogue](https://imslp.org/wiki/String_Octet,_Op.20_(Mendelssohn,_Felix)); the first marking is also commonly printed with “ma,” as in [this programme note](https://users.sussex.ac.uk/~cjd/WebProgNotes/pdfs/MendelssohnOctet.pdf). Confirm the exact wording against the edition chosen for import.

## Beethoven: Symphony No. 5 in C minor, Op. 67

- [x] I. Allegro con brio — built, **7:16**; review remains separate from coverage.
- [ ] II. Andante con moto — missing.
- [ ] III. Allegro (Scherzo) — missing.
- [ ] IV. Allegro (Finale) — missing.

Existing source, recipe, and review: [Beethoven preparation](../source/beethoven-symphony-5/README.md). Current build: `scratch/beethoven-preview-v4/player/assets/score.json`.

Plan III and IV together when selecting audio: III leads directly into IV, so preserve their uninterrupted transition. The finale adds piccolo, contrabassoon, and three trombones; the first movement's instrument list is insufficient for the entire symphony. Verify the new parts and portraits when that import begins. [Eastman movement and instrumentation reference](https://www.esm.rochester.edu/beethoven/symphony-no-5/).

## Mozart: Piano Concerto No. 21 in C major, K. 467

- [ ] I. Allegro maestoso — missing.
- [x] II. Andante — built, **8:15**; review remains separate from coverage.
- [ ] III. Allegro vivace assai — missing.

Existing source, recipe, and review: [Mozart preparation](../source/mozart-piano-concerto-21/README.md). Current build: `scratch/mozart-preview-v5/player/assets/score.json`.

Retain one piano identity across its two staves, with individual orchestral players on separate rows. Check the outer movements' full orchestration and match any performed cadenzas to usable notation. Do not assume the Andante's part list or timing conventions cover the entire concerto. [Boston Symphony movement reference](https://www.bso.org/works/mozart-piano-concerto-no-21).

## Vivaldi: The Four Seasons

### Spring — Concerto in E major, Op. 8, No. 1, RV 269

- [ ] I. Allegro — missing.
- [ ] II. Largo e pianissimo sempre — missing.
- [ ] III. Allegro pastorale — missing.

### Summer — Concerto in G minor, Op. 8, No. 2, RV 315

- [ ] I. Allegro non molto — missing; recommended next build.
- [ ] II. Adagio e piano – Presto e forte — missing; completes Summer after I.
- [x] III. Presto — built, **2:39**; ready for Lance's listening review.

### Autumn — Concerto in F major, Op. 8, No. 3, RV 293

- [ ] I. Allegro — missing.
- [ ] II. Adagio molto — missing.
- [ ] III. Allegro — missing.

### Winter — Concerto in F minor, Op. 8, No. 4, RV 297

- [ ] I. Allegro non molto — missing.
- [ ] II. Largo — missing.
- [ ] III. Allegro — missing.

Movement order and titles: [Four Seasons structure reference](https://en.wikipedia.org/wiki/The_Four_Seasons#Structure).

Existing source, recipe, correction map, and review: [Summer finale preparation](../source/vivaldi-summer/README.md). Current build: `scratch/vivaldi-preview-v7/player/assets/score.json`.

Start recording research with the existing John Harrison / Wichita State University Chamber Players performance cycle. [Harrison's page](https://johnharrison.cc/the-four-seasons/) identifies the recording and its license. Each remaining audio file and score still needs its own coverage and provenance check. Summer's retained Mutopia reference archive covers the whole concerto, but a reference score alone is not a prepared, aligned movement. Do not apply the finale's correction map to other movements.

## Where to resume

1. Read this checklist and the chosen work's source README. Check current files and any listening feedback before proceeding.
2. Recommended immediate sequence: Summer I, then Summer II, making one complete concerto. This is a recommendation for the next session, not a build started by this documentation task. The other work groups remain queued; no order between them has been committed.
3. For each missing movement, select the complete score and human recording, verify all independent parts and performance order, then use the [existing preparation workflow](adding-a-piece.md). Missing-source rows above do not imply that MusicXML, audio, or reuse permissions have already been verified.
4. Keep the existing built movements intact. Review the new movement's notation, timing, opening, ending, and any transition to the next movement before acceptance. Do not shorten a movement to work around an import problem.
5. Update this file in the same session: check the built movement, record its actual recording duration and durable recipe/review links, update totals, and state whether listening acceptance is pending. Only call a whole work complete once every listed movement is built and reviewed.

The original task created the backlog only; Lance subsequently authorized committing it with the player/repertoire checkpoint. It does not authorize automatic ingestion of all 19 movements, a library/navigation redesign, homepage label edits, or deployment. The completion-first priority replaces the older “choose another contrasting piece” direction.

## Verification snapshot

The four built statuses and durations above were checked against their generated `score.json` files on 3 October 2026. Revisions: Mendelssohn `a83f972cdced056a`; Beethoven `166e350786bf6c66`; Mozart `a2c5bfed75bb16e0`; Vivaldi `dbaef6b5864bc329`. Scratch builds and running ports are replaceable local outputs; source recipes and this checklist are the durable continuation points. Recheck files and server availability before claiming a link is live.
