# Reproducing the Superman source conversion

The editable MusicXML is canonical. The compressed structured snapshot retains
BRF line/column addresses and printed correction addresses. Regenerate it
without C++ or network access using `prepare_full_source.py --output` with a
new destination in `scratch/`, then run `test_full_source.py`.

The unchanged original is `../reference/braille-orch-superman-march.brf`. The
complete printed conductor score and parts remain beside it. Neither that
reference nor the purchased FLAC is browser content.

## Rebuilding from the original Braille

Stage these Python and C++ files into an immediate child of the repository's
ignored `scratch/`, such as `scratch/superman-rebuild/`. They are the actual
converter for this source, not a general-purpose Braille importer.

1. Clone [BMC](https://github.com/mlang/bmc) into the working directory's
   `bmc/`, checking out `d77eaeee2362e6ea544bc76f06fb2ba2a2dfe428`.
2. Apply `bmc-superman.patch` in that checkout. Copy the supplied `config.hpp`
   into `bmc/`.
3. Extract [Boost 1.85.0](https://archives.boost.io/release/1.85.0/source/boost_1_85_0.tar.gz)
   as `boost_1_85_0/` beside `bmc/`. Archive SHA-256:
   `7009fe1faa1697476bdc7027703a2badb84e849b7b0baad5086b087b971f8617`.
   Only headers are used; no global installation is required.
4. Run staged `build.py`, `extract.py`, `trial_sections.py`,
   `trial_keyboards.py`, `trial_fullparts.py`, `trial_fullkeyboards.py`,
   `assemble_candidate.py`, `export_candidate.py`, and
   `check_complete_pilot.py`, in that order. Every full part must decode to
   121 BRF bars. The assembler restores the three missing printed measures.
5. Compare the result with the frozen snapshot and inspect differences. Do not
   silently replace a reviewed source or its hash.

`build.py` is the macOS/clang build used here. It checks translation-unit
timestamps: touch `decode.cpp` after editing a semantic header, and the
corresponding library `.cpp` after editing a grammar header. Do not run
concurrent builds. Objects, extracted Boost, and the upstream checkout remain
ignored working assets.

BMC and custom `decode.cpp` are GPL-3.0; see `LICENSE-BMC.txt` and upstream
copyright notices in the patch. The music and recording have separate rights.

## Concrete decoder corrections

This source requires compound 7:6, 8:6, and 9:6 groups, natural-beat partial
repeats, whole-bar repeats with ties, interval doubling, and independent voices.
The JSON exporter rejects compiler diagnostics and nonpositive durations.

Chord intervals are measured from the written base note, as specified in
[BANA Music Braille Code 2015, section 9.1](https://www.brailleauthority.org/music/Music_Braille_Code_2015.pdf).
An interval with an explicit octave is a real additional chord pitch, not the
second cell of a doubling instruction. Annotation mapping tracks character
origins through normalization. Repetition signs are postfix; doubling closes
on the final marked note. Independent voices retain separate directions.

Exact durations and notehead coverage are engineering checks. They do not
establish a full independent musical audit. The printed fixtures and actual
recording remain the acceptance references.
