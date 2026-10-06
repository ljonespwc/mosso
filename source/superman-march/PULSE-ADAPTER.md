# Superman's shared pulse clock

`pulse_adapter.py` is the source-specific bridge for the printed 4/4 and 12/8
parts. Each complete bar occupies four shared pulses. Written 12/8 quarters
therefore scale by 2/3; written 4/4 quarters scale by 1. This is the relationship
checked in Flute I and Horn I, printed bars 41–49. Unreviewed meters and missing
bars fail rather than being stretched to fit.

The preserved MusicXML keeps its actual meter, note types, dots, tuplets,
durations, transposition, and ties. The existing MusicXML importer runs against
each part's own written boundaries. Source events retain exact local onset and
duration fractions alongside common playback coordinates. The independent
source audit checks both clocks and then reuses the established pitch/cursor
validator on each part. Event IDs remain unique across the full score.

Notation preparation works in temporary files on local written clocks, using
the existing measured-repeat and engraving code. The expanded events then
return to the common playback clock. For example, explicitly measured eighths
in a 12/8 bar remain eighths on the page and occupy one third of a shared pulse.
Free ornaments receive no invented attacks. The original source-event file is
never temporarily overwritten during engraving.

Visual inspection caught a separate Verovio import omission: the horn's local
meter changes were present in MusicXML but absent from its engraving. The
adapter restores those signatures from the source into the affected MEI staff
layers and renders again. Notes are unchanged. The regression checks visible
horn signatures at printed bars 43 and 49 while the flute remains in 12/8.
This uses MEI's [staff meter representation](https://music-encoding.org/guidelines/v5/attribute-classes/att.staffDef.vis.html);
the actual rendered fixture, rather than documentation alone, verifies it.

From the project root:

```sh
DYLD_FALLBACK_LIBRARY_PATH=/opt/homebrew/lib .venv/bin/python \
  source/superman-march/test_pulse_adapter.py
```

Ten tests pass: all 117 independently checked source events, exact local
fractions and common coordinates, unchanged written values/meters/tuplets,
complete 91-note engraving with 84 real attacks, corrupted-clock rejection,
unsupported/incomplete meter rejection, and a synthetic explicit-repeat case.
Four additional checks cover exact note/rest endpoints for hairpins, including
bar boundaries, explicitly cross-staff endings, and rejection of unresolvable
or zero-length spans. This avoids Verovio resolving a staff-local timestamp
against another staff's meter after the MEI reload. Endpoints are never moved
to the nearest convenient note.
The actual two-part proof is in ignored `scratch/superman-pulse-proof-v2/`.
It also passes through the shared asset exporter and produces three raster
tiles; `retimed-passage.png` shows the resulting beams, slurs, and tuplets.
For this explicit mixed-meter source only, the exporter warps engraving
geometry separately for each part's clock. Ordinary scores keep the existing
shared warp. Both staves of a grand staff still share their part's clock.
Empty hidden tuplet-number placeholders created by the MEI round trip are
removed from the SVG; visible notation and musical events remain unchanged.

The complete recipe explicitly enables `musicxml_flagged_tremolos` after
checking Violin I's one-slash eighth notes against printed bars 119–120.
Those marks expand to measured sixteenths; free tremolos and alternating-note
tremolos remain written. The shared importer defaults this new case off so
existing editions retain their reviewed behavior on rebuild. E.T. already
handles its separately reviewed string shorthand in its own source adapter.

This verifies the conversion mechanism against a checked passage. It does not
establish that the remaining source transcription is correct or that the full
recording is aligned. The full-score adapter must provide checked written XML
and use these functions; registration in the nine-stage preparation command
must not bypass the source audit or declare unverified notes complete.
