# Jurassic Park release

Lance approved the completed homepage and player for an isolated commit, push,
and production deployment on 5 October 2026.

## Scope

- Homepage card and its square artwork treatment.
- `/pieces/jurassic-park-theme/`: the complete 5:37 performance, 96 bars,
  26 labeled source parts, 28 staves, and 12,241 animated notes.
- P1 scarlet fossil artwork and B2 golden lakeshore default, selected by Lance.
- Completed About this piece, attribution, and all instrument portraits.
- Dedicated share image and canonical/social metadata.

The shared runtime and the existing sixteen players are unchanged. E.T.,
Superman, Test Drive, and unfinished offline preparation changes are excluded.
This release ships the checked browser assets; the full acquisition and
preparation workspace remains preserved separately in the primary checkout.

## Preserved provenance

The score is sergeidave's acquired MusicXML transcription:
https://musescore.com/user/50499/scores/9891109

Original MXL SHA-256:
`7da9b33d8b080c6af923ea398de4f3528a9f6016902eb27a34539edebf542627`.

Recording: John Williams conducting the Berliner Philharmoniker, *John
Williams: The Berlin Concert*, Theme from Jurassic Park. Purchased from Qobuz;
℗ 2022 Deutsche Grammophon GmbH, Berlin. ISRC: `DEN962136107`.

Original FLAC SHA-256:
`1d7ddacb822f51c94c933a11d4f663c9bdd4985d3e2420b9c1a8bf41627bfd9d`.

Browser recording SHA-256:
`4ae51e8dc509d320e82047dd2f43fd132c1ba3f16c8ea02ed7219661fdcd27bb`.

Asset revision: `874e507bacfd2f31`. All note/timing/layout data, score tiles,
and recording bytes retain the reviewed synchronization. Paired performers
share rows where the source combines their staves; the credits state this.

The poster, landscape, and miniatures are generated illustrations. The P1
1254 × 1254 and B2 1672 × 941 masters and exact prompts remain under
`artwork-study/` in the primary checkout. Delivery WebPs preserve those pixel
dimensions. The original FLAC, original score, and source artwork are not included
in the public site build; only prepared player assets and web artwork are served.

## Release checks

Validate the isolated checkout using the standard build and verification
commands before pushing. Then confirm the production deployment's exact Git
revision, the public homepage and piece route, asset hashes, audio byte ranges,
and actual browser playback. Local evidence is kept in the primary checkout's
ignored `scratch/jurassic-release/` directory.
