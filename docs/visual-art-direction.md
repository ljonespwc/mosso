# Mosso: the score as visual art

Discussion record · 4 October 2026

## Start here

Lance wants Mosso to become a visual experience people return to for the pleasure of watching, with moments striking enough that they want to share them. The real performance and scrolling score remain the foundation.

After reviewing the six ideas below, Lance said: **“I love those six ideas.”** He asked to preserve the discussion and explain how to experiment while protecting the existing product.

## Decision, 5 October 2026

After reviewing all six studies, Lance selected **Filaments, Weave, and Ensemble** and rejected **Materials, Stillness, and Imprint**. He requested that the selected three become the shared player presentation everywhere and that the experimental setup be taken down.

The selected three are integrated together in the main app, without study controls or an experimental mode. They apply to all fifteen current movements and to new players using the shared runtime. [The accepted visual effects](visual-effects.md) records the implementation and verification. Lance subsequently requested a clean commit, GitHub push, and verification of the resulting Vercel production deployment.

The original six ideas and exploration approach below are retained as the durable discussion record Lance requested. They are historical context, not instructions to restart the rejected studies.

## Exploration history

- **Discussion source:** this document, linked from the original checkout’s `HANDOFF.md`.
- **Experimental copy:** the managed worktree `visual-art-lab`, now retired from active development. Its recoverable snapshot belongs to this chat.
- **Local branch:** `codex/visual-art-lab`.
- **Starting commit:** `98b48cc81a5f3083d96dac0eea7270cdd3ee3987`.
- **Comparison stage:** the isolated Octet, Mozart, and Beethoven each had Original plus six individual study buttons. A separate Combine menu retained earlier combinations and added All six. Study guides and source are preserved in the worktree snapshot; the active player contains only the selected effects.
- **Lance's first review:** “I really like the luminous filaments or whatever. I'm a fan.” He supports retaining the filaments as the foundation for further experiments and likes the Octet's variety. This is positive artistic feedback on the local prototype, not release approval.
- **Second experiment:** Lance authorized woven repetitions after discussing the three-way comparison. His first response: “Pretty mesmerizing. I like how you've given me these tabs to look at the differences.” Keep the comparison views as experiments develop.
- **Third experiment:** Lance authorized rare shared ensemble sculptures after discussing their cross-row form. The Octet study has 11 score-derived shared arrivals. Review at 0:19, 2:09, and 2:34.
- **Independent comparisons:** Lance wanted to see individual effects clearly rather than accumulating every new experiment on the previous one. Each of the six buttons now enables only its own study. Combinations remain optional, and the first three accepted comparison images are preserved.
- **Remaining experiments:** before going to bed, Lance asked to build all six controls and the three remaining studies and continue until tested. Instrument materials, charged stillness, and the ending imprint were implemented and tested, then rejected in his subsequent artistic review.

## The ambition

Create visual moments people remember and look forward to seeing again: an entrance, a gathering pattern, a physically satisfying release. The music supplies the timing and drama. Quiet passages should be capable of being as visually absorbing as busy ones.

The current player already reveals musical activity through five score-derived effects, instrument colour and activity, and a broad recording-energy glow. Much of its expression is concentrated into short bursts around the sounding notes. The opportunity is to develop shape, material, continuity, contrast, and visual anticipation around that foundation.

## The six ideas

### 1. Let the music leave a luminous wake

As notes pass the playing line, their effects could stretch, curl, and dissolve into delicate traces—something between long-exposure photography and ink suspended in water. A fast run would briefly draw a flowing shape; a sparse passage would leave just a few beautiful marks surrounded by darkness. These would read as an afterimage, distinct from the illumination showing which notes are still sounding.

### 2. Give instruments different physical qualities

Colour already identifies the parts. Motion and material could make their identities much richer. Bowed strings might produce fine, elastic filaments; woodwinds, soft translucent forms; piano attacks, crystalline flashes with little refracted edges; brass, broad metallic folds of light. You could begin to recognize an instrument’s contribution through its movement alone. Mozart’s piano entering would feel like a new material entering the composition.

### 3. Make repeated notes gradually construct something

Imagine each attack adding another fine thread to a small woven form. Through a long repeated figure, it becomes denser, brighter, and more intricate. At the confirmed ending, the structure unfurls and dissolves. The current charge-and-release effect already provides the musical foundation; this would give that process a visibly developing shape. The viewer gets to anticipate its completion.

### 4. Let exceptional ensemble arrivals become one shared artwork

At a few especially strong coordinated arrivals, the participating colours could briefly form a single luminous structure spanning the score: a folded fan, a curved canopy, or an intricate arrangement of filaments. Each part would contribute to the whole. This is the boldest departure from the current treatment because it would deliberately let selected effects extend beyond their lanes, while keeping the notation readable. It could produce the “you have to see this bit” moments.

### 5. Make stillness feel charged

Beethoven’s pauses offer a particularly good opportunity. Residual light could slow, thin, and almost hang in place during a rest. The next attack would break that suspension. In quieter music, one sustained note could have a beautifully controlled, slowly changing surface. That gives someone a reason to keep watching even when very little is happening—and makes the next burst feel enormous.

### 6. Let the ending leave an imprint

A more ambitious direction: faint traces collected through the performance could settle into an abstract composition after the final sound fades. Its colours, density, and shapes would come from what actually happened in that movement. The ending would have a visual afterglow: a recognizable image belonging to that particular performance, held for a moment before disappearing.

## The first artistic combination to explore

The initial recommendation is **luminous wakes, woven repetitions, and occasional shared ensemble sculptures**: ideas 1, 3, and 4. They extend musical events the player already recognizes and could form one coherent visual language.

Imagine the Octet’s opening: the second cello leaves a fine green trace. Other colours enter, and their activity begins creating overlapping patterns. Repetitions gather into tightly woven forms. At a major ensemble arrival, those colours briefly open into one larger composition, then clear so the score has space again.

This is a starting hypothesis, not a decision to combine every effect at full strength. The first moving comparison should help us choose the visual material and degree of restraint.

## Historical exploration approach

### Preserve the current product in its existing checkout

The agreed approach used a separate local Git worktree on `codex/visual-art-lab`. A worktree is another working folder for the same repository: experiments can change there while the current checkout remains available as the reference. That isolation served the completed comparison; it is no longer the active development path.

At the start of this exploration, the checkout was clean on `main` at `98b48cc81a5f3083d96dac0eea7270cdd3ee3987` before these documentation edits. That was the code checkpoint, not a production-deployment verification. Older V9 archives predate later player improvements and are historical references, not the starting copy.

Keep the experimental branch local during exploration. Pushing `main` deploys production, and other pushed branches can create Vercel previews. Publication remains a separate action.

### Start with the existing complete Octet

Use the complete current finale, its exact human recording, score, timing anchors, portraits, and prepared artwork. There is no need to re-import the music, regenerate its assets, or create a second repertoire entry.

Review selected short passages repeatedly inside that complete player: successive opening entrances, a dense passage, a long repeated figure, a coordinated arrival, a quieter held passage, and the natural ending. Review bookmarks may use timestamps; the effects themselves should follow musical data rather than hard-coded Octet bars.

The Octet is a useful first canvas because it has eight readable lanes and a range of relevant patterns. It cannot establish the success of contrasting instrument materials because all eight parts are strings.

### Change the presentation in the isolated copy

All current piece pages load the shared `app/player.js`, which imports the shared effect modules. **Copying only the Octet HTML page would not isolate an experiment.** Its script links would still reach the common runtime unless those dependencies were also separated.

The worktree supplies that separation without creating a permanent second application. Within it, keep the existing rendering available and add a small experimental renderer alongside it. Reuse the existing Canvas 2D player, score data, pattern detection, and audio clock. Modify only the composition points needed for the trial; decide whether deeper rendering changes are necessary from observed results.

Provide one temporary **Original / Experiment** comparison control. Both views should use the same playback position, focus, background, and audio element, so switching does not restart the music or change the comparison conditions. Add individual effect switches only as useful local review controls. These controls are not automatically a proposal for the public product.

The unmodified player can also run separately as a reference on another local port. Use available ports rather than assuming old preview addresses still work. Temporary captures and measurements belong in ignored `scratch/`; accepted decisions belong here or in a linked durable document.

### Build in small artistic passes

| Pass | What to explore | Why this order |
| --- | --- | --- |
| First | Luminous wakes in the Octet | Establish the visual material, readability, and decay before combining effects. |
| Second | Woven repetitions | Test anticipation and release using the existing repeated-note cues. |
| Third | Rare shared ensemble sculptures | Explore the larger payoff once the quieter visual language works. |
| Fourth | Instrument materials and charged stillness in Mozart and Beethoven | Test piano/wind/brass contrast, spacious passages, rests, and dense orchestration. |
| Fifth | The ending imprint | Explore this distinct, more ambitious composition after the visual language is established. |

Use Vivaldi Summer to check that rapid repeated notes and runs stay clear. Return to the full Octet and longer playback once the short comparisons work; a striking ten-second sample is not enough to establish a satisfying full movement.

## Technical boundaries that matter to the art

- **Musical truth stays intact.** Keep the recording, score, alignment, ties, and real attacks. Decorative afterimages do not indicate an additional sounding note. A repeated figure ends only where the score confirms it.
- **Seeking must reproduce the same image.** Compute wakes and woven forms from note or cue time, with a bounded look-back window. Do not rely on particles accumulated since pressing Play. The final imprint would need a compact summary derived from the performance data, so seeking to the ending gives the same result as watching through.
- **Longer trails need an intentional lookup change.** The current note index and effect windows are short; increasing opacity or lifetime alone would not supply older events. Keep the extension local to the experiment and bound the amount drawn per frame.
- **Shared sculpture needs different clipping and layering.** The existing effects are clipped to instrument lanes. Idea 4 deliberately explores an exception for rare coordinated events. Keep the score readable above or through that structure and agree on the result before adopting a broader rule in the main player.
- **Instrument materials are art direction.** They need consistent part/family identity, not isolated audio or claims of measuring each instrument’s loudness. Verify what metadata is available when prototyping this pass.
- **Focus and reduced motion remain meaningful.** Visual focus retains full-ensemble audio. Decide how a shared artwork recedes when one row is focused; suppress decorative motion appropriately without losing ordinary note illumination.
- **Build on current modules.** `app/patterns.mjs` detects musical cues; `app/pattern-effects.mjs` draws them; `app/dynamics.mjs` supplies recording-energy light; `app/player.js` combines layers against audio time. Start there without a framework migration, new service, or general plugin architecture.

The earlier texture, theme-handoff, and phrase-arc experiment remains retired. These six directions do not silently restore that implementation. The current [visualization principles](visualization-principles.md) remain the reference; any accepted change to spatial containment or visual behavior should be documented explicitly.

## How to decide what earns a place in Mosso

Compare the same passages and settings with the original. Look for beauty in quiet moments, a clear relationship to the music, satisfying buildup and release, readable notation, and enough restraint for a whole movement. Check how it looks with the default scenery and with No background.

Before integration, review affected playback, pause, seek, restart, focus, fullscreen, and reduced-motion behavior in the browser. Run the relevant pattern, runtime, and dynamics checks, including meaningful checks for the new behavior. Check performance on the dense Beethoven score as well as the Octet. Do not claim listening or aesthetic acceptance from automated tests alone.

After Lance selects a result, bring the selected rendering changes back into the shared player and check the remaining library. Decide explicitly whether the result replaces the original presentation or becomes an optional style. Remove temporary review controls that have no user-facing purpose. Commit and deployment follow the authorization in that later session.

## Decisions now settled

The first three studies become the default presentation together, without a public style switch. Shared sculptures use the played-score clipping and focus behavior documented in the accepted principles. Materials, Stillness, and Imprint are retired. Publication of this selected result was subsequently authorized; further artistic refinement remains a separate request.
