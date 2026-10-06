"""Prepare a recipe into a separate playable preview and musical review report.

Run with the source-stage Python environment. Inputs are never edited; output
must be a fresh directory. The adapter registry deliberately lists only proven
source readers. Supporting a new edition requires a checked adapter.
"""
from pathlib import Path
from collections import Counter
from datetime import datetime, timezone
import argparse
import hashlib
import html
import importlib
import importlib.metadata
import json
import math
import os
import re
import shutil
import subprocess
import sys
import time
from bisect import bisect_right
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[2]
APP = ROOT/'app'
ADAPTERS = {'mendelssohn-octet-finale': ('source/mendelssohn-octet', 'adapter_finale'),
            'et-flying-theme-diagnostic': ('source/et-flying-theme', 'adapter_et'),
            'test-drive-2010-3m20': ('source/test-drive', 'adapter_test_drive'),
            'superman-march-local': ('source/superman-march', 'adapter_superman'),
            'dvorak-symphony-9-finale': ('source/dvorak-symphony-9', 'adapter_dvorak'),
            'beethoven-symphony-5-first': ('source/beethoven-symphony-5', 'adapter_beethoven'),
            'mozart-piano-concerto-21-andante': ('source/mozart-piano-concerto-21', 'adapter_mozart'),
            'vivaldi-summer-presto': ('source/vivaldi-summer', 'adapter_vivaldi'),
            'vivaldi-spring': ('source/vivaldi-spring', 'adapter_spring'),
            'vivaldi-summer-remaining': ('source/vivaldi-summer', 'adapter_summer_movements'),
            'vivaldi-autumn': ('source/vivaldi-autumn', 'adapter_autumn'),
            'vivaldi-winter-1': ('source/vivaldi-winter', 'adapter_winter'),
            'vivaldi-winter-2': ('source/vivaldi-winter', 'adapter_winter'),
            'vivaldi-winter-3': ('source/vivaldi-winter', 'adapter_winter')}
FONTS = ['/System/Library/Fonts/Supplemental/Baskerville.ttc',
         '/System/Library/Fonts/HelveticaNeue.ttc',
         '/System/Library/Fonts/Supplemental/Arial Bold.ttf']


def read(path):
    return json.loads(path.read_text())


def write(path, value):
    path.write_text(json.dumps(value, indent=2, allow_nan=False)+'\n')


def fingerprint(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)


def bar_beats(piece):
    return piece.get('bar_beats', [i*piece['beats_per_bar'] for i in range(piece['bars']+1)])


def load_recipe(path):
    recipe = read(path)
    fields = {'id', 'source', 'recording', 'portraits', 'reviewed_anchors', 'about', 'piece'}
    require(isinstance(recipe, dict) and set(recipe) == fields,
            f'Recipe needs exactly these fields: {", ".join(sorted(fields))}')
    require(isinstance(recipe['id'], str) and re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', recipe['id']),
            'Recipe id must use lowercase letters, digits, and hyphens')
    source = recipe['source']
    require(isinstance(source, dict) and set(source) == {'adapter', 'directory'},
            'Source requires adapter and directory')
    require(source['adapter'] in ADAPTERS,
            f'Unsupported source adapter: {source["adapter"]}. Supported: {", ".join(ADAPTERS)}')
    piece = recipe['piece']
    require(isinstance(piece, dict), 'piece must be an object')
    for key in ('title', 'composer', 'work', 'movement', 'performer', 'credit_line'):
        require(isinstance(piece.get(key), str) and piece[key].strip(), f'Missing piece.{key}')
    require(isinstance(piece.get('bars'), int) and not isinstance(piece['bars'], bool) and piece['bars'] > 0,
            'piece.bars must be a positive integer')
    meter = piece.get('beats_per_bar')
    require(number(meter) and meter > 0 and abs(meter*2-round(meter*2)) < 1e-6,
            'Constant meter must use half-quarter beat units')
    boundaries = bar_beats(piece)
    require(isinstance(boundaries,list) and len(boundaries)==piece['bars']+1 and boundaries[0]==0
            and all(number(b) and b*2==round(b*2) for b in boundaries)
            and all(b>a for a,b in zip(boundaries,boundaries[1:])), 'Invalid measure boundaries')
    if 'source_measures' in piece:
        require(len(piece['source_measures'])==piece['bars'] and
                all(isinstance(m,int) and 1<=m<=piece.get('written_bars',0) for m in piece['source_measures']),
                'Invalid written measure map')
    parts = piece.get('parts')
    require(isinstance(parts, list) and parts, 'piece.parts must be a nonempty list')
    for index, part in enumerate(parts):
        require(isinstance(part, dict) and isinstance(part.get('name'), str) and part['name'].strip(),
                f'Part {index+1} needs a name')
        require(part.get('clef') in ('G', 'C', 'F', 'percussion'), f'Unsupported clef in part {index+1}')
        clefs = part.get('staff_clefs', [part['clef']])
        require(isinstance(clefs,list) and 1 <= len(clefs) <= 2 and all(c in ('G','C','F','percussion') for c in clefs),
                f'Invalid staff clefs in part {index+1}')
        require(isinstance(part.get('color'), str) and re.fullmatch(r'#[0-9a-fA-F]{6}', part['color']),
                f'Part {index+1} needs a six-digit colour')
        require(isinstance(part.get('portrait'), str) and re.fullmatch(r'[\w-]+', part['portrait']),
                f'Part {index+1} needs a portrait filename stem')
        require('portrait_missing' not in part or isinstance(part['portrait_missing'], bool),
                f'Part {index+1} portrait_missing must be boolean')
    paths = {}
    for key, value in [('directory', source['directory'])] + [(k, recipe[k]) for k in
                      ('recording', 'portraits', 'reviewed_anchors', 'about')]:
        require(isinstance(value, str) and value, f'{key} must be a path relative to the recipe')
        paths[key] = (path.parent/value).resolve()
    return recipe, paths


def claim_output(output, cache, inputs):
    # Never allow a typo to place generated files inside source, app, or Git.
    for protected in [ROOT/'source', APP, ROOT/'.git', cache, *inputs]:
        require(not (output == protected or output in protected.parents or protected in output.parents),
                f'Output overlaps protected input/cache: {protected}')
    for protected in [ROOT/'source', APP, ROOT/'.git', *inputs]:
        require(not (cache == protected or cache in protected.parents or protected in cache.parents),
                f'Cache overlaps protected input: {protected}')
    require(not output.exists() or (output.is_dir() and not any(output.iterdir())),
            f'Output must be a new or empty directory: {output}')
    output.mkdir(parents=True, exist_ok=True)


def validate_anchors(path, end_beat, duration):
    anchors = read(path)
    require(isinstance(anchors, list), 'Timing corrections must be a JSON array')
    last_beat = last_time = -1
    for anchor in anchors:
        require(isinstance(anchor, dict) and set(anchor) == {'beat', 'time'},
                'Each timing correction needs exactly beat and time')
        beat, moment = anchor['beat'], anchor['time']
        require(number(beat) and number(moment), 'Timing corrections must be finite numbers')
        require(0 <= beat <= end_beat and abs(beat*2-round(beat*2)) < 1e-6,
                'Timing correction beat is outside the score or off the half-quarter grid')
        require(0 <= moment <= duration, 'Timing correction is outside the recording')
        require(beat > last_beat and moment > last_time,
                'Timing corrections must have strictly increasing beats and times')
        last_beat, last_time = beat, moment
    return anchors


def validate_source(assets, piece):
    """Independently compare MusicXML cursors/pitches with imported events."""
    score = ET.parse(assets/'source-score.musicxml').getroot()
    events = read(assets/'source-events.json') + read(assets/'rests.json')
    expected = {event['id']: event for event in events}
    require(len(expected) == len(events), 'Duplicate source event IDs')
    parts = score.findall('part')
    require(len(parts) == len(piece['parts']), 'MusicXML part count differs from recipe')
    boundaries = bar_beats(piece)
    seen, ornaments = set(), []
    for pi, part in enumerate(parts):
        measures = part.findall('measure')
        require(len(measures) == piece['bars'], f'Incomplete part {pi+1}')
        divisions = None
        transpose = 0
        for mi, measure in enumerate(measures):
            divisions = int(measure.findtext('attributes/divisions', divisions))
            transposition = measure.find('attributes/transpose')
            if transposition is not None:
                transpose = int(transposition.findtext('chromatic','0')) + 12*int(transposition.findtext('octave-change','0'))
            cursor = onset = boundaries[mi]
            for node in measure:
                duration = int(node.findtext('duration', '0'))/divisions
                if node.tag == 'backup': cursor -= duration
                elif node.tag == 'forward': cursor += duration
                elif node.tag == 'note':
                    if node.find('chord') is None: onset = cursor
                    event = expected.get(node.get('id'))
                    require(event is not None and event['id'] not in seen, 'Missing or duplicate MusicXML note ID')
                    seen.add(event['id'])
                    require(math.isclose(onset,event['beat'],abs_tol=1e-8) and
                            math.isclose(duration,event['duration'],abs_tol=1e-8) and pi==event['part'],
                            f'MusicXML/event timing mismatch: {event["id"]}')
                    require(int(node.findtext('staff','1')) == event.get('staff',1) and
                            node.findtext('voice','1') == str(event.get('voice','1')),
                            f'MusicXML/event staff or voice mismatch: {event["id"]}')
                    pitch = node.find('pitch')
                    if pitch is not None:
                        value = (int(pitch.findtext('octave'))+1)*12 + {'C':0,'D':2,'E':4,'F':5,'G':7,'A':9,'B':11}[pitch.findtext('step')] + int(pitch.findtext('alter', '0'))
                        require(value+transpose == event['pitch'], f'MusicXML/event sounding pitch mismatch: {event["id"]}')
                        require(value == event.get('written_pitch',value), f'MusicXML/event written pitch mismatch: {event["id"]}')
                        require(not event.get('unpitched'), f'Pitched note marked unpitched: {event["id"]}')
                    elif node.find('unpitched') is not None:
                        require(event.get('unpitched') is True and event.get('pitch') is None
                                and event.get('written_pitch') is None,
                                f'Unpitched note has a fabricated pitch: {event["id"]}')
                        require(node.findtext('unpitched/display-step') == event.get('display_step')
                                and int(node.findtext('unpitched/display-octave')) == event.get('display_octave'),
                                f'Unpitched staff position mismatch: {event["id"]}')
                    kinds = ['grace'] if node.find('grace') is not None else []
                    kinds += [n.tag for n in node.findall('notations/ornaments/*')
                              if n.tag in ('trill-mark', 'turn', 'delayed-turn')]
                    for kind in kinds:
                        ornaments.append(dict(kind=kind, part=pi, measure=mi+1, beat=onset, sourceId=event['id']))
                    if node.find('chord') is None: cursor += duration
    require(seen == set(expected), 'Imported events are missing from the MusicXML')
    return dict(parts=len(parts), bars=piece['bars'], events=len(events), ornaments=ornaments)


def build_preview(player, piece, about):
    for path in APP.iterdir():
        if path.suffix in ('.js', '.mjs', '.css') and not path.name.startswith('verify_'):
            shutil.copyfile(path, player/path.name)
    shutil.copyfile(APP/'serve.py', player/'serve.py')
    shutil.copytree(APP/'brand', player/'brand', dirs_exist_ok=True)
    shutil.copytree(APP/'backgrounds', player/'backgrounds', dirs_exist_ok=True)
    page = (APP/'pieces/mendelssohn-octet/index.html').read_text()
    # The hosted Octet uses shared root assets; independent previews own assets/.
    page = page.replace(' data-assets="../../assets/"', '')
    # Keep the approved layout choice through both generation and UI-only refresh.
    score_fit = piece.get('score_fit')
    require(score_fit in (None, 'height'), 'Unsupported score fit')
    if score_fit == 'height':
        page = page.replace('id="player"', 'id="player" data-score-fit="height"', 1)
        score_end = '    </div>\n      </div>\n    <div class="transport">'
        require(page.count(score_end) == 1, 'Score attribution insertion point is missing')
        page = page.replace(score_end, '    </div>\n      <p class="score-attribution" id="score-attribution"></p>\n      </div>\n    <div class="transport">', 1)
    # A new piece must not inherit the Octet's chosen atmosphere.
    page = re.sub(r' data-default-background="[^"]*"', '', page)
    background = piece.get('default_background')
    if background:
        require(isinstance(background, str) and re.fullmatch(r'[a-z0-9-]+', background)
                and (APP/'backgrounds'/f'{background}.webp').is_file(), 'Unsupported default background')
        # A piece's selected scene need not be added to every other player's picker.
        if f'data-background="{background}"' not in page:
            original = '<button id="background-original" type="button" data-background="" aria-pressed="true">No background</button>'
            require(original in page, 'Background picker insertion point is missing')
            label = html.escape(piece.get('default_background_label', background.replace('-', ' ').capitalize()))
            page = page.replace(original, original + f'\n          <button type="button" data-background="{background}" aria-pressed="false">{label}</button>', 1)
        page = page.replace('id="player"', f'id="player" data-default-background="{background}"', 1)
    page = re.sub(r'((?:href|src)=")\.\./\.\./', r'\1', page)
    # Unpublished imports must not inherit the Octet's production URL or share card.
    page = re.sub(r'  <!-- social-preview:start -->.*?  <!-- social-preview:end -->\n', '', page, flags=re.S)
    page = page.replace('<body>', '<body data-local-preview>')
    # Standalone review servers do not host the feedback API/page.
    page = page.replace('href="/feedback/"', 'href="https://playmosso.com/feedback/"')
    page = re.sub(r'<title>.*?</title>', lambda _: '<title>'+html.escape(piece['title'])+' — Mosso</title>', page)
    page = re.sub(r'(<canvas[^>]*aria-label=")[^"]*', r'\1Scrolling score with live note illumination.', page)
    page, count = re.subn(r'<!-- piece-information:start -->.*?<!-- piece-information:end -->',
                         lambda _: '<!-- piece-information:start -->\n'+about.read_text().strip()+'\n<!-- piece-information:end -->',
                         page, flags=re.S)
    require(count == 1, 'Player template needs one piece-information slot')
    (player/'index.html').write_text(page)


def refresh_preview(recipe_path, output):
    """Update an existing local player's UI without regenerating musical assets."""
    recipe_path, output = recipe_path.resolve(), output.resolve()
    require(output.is_relative_to(ROOT/'scratch'), 'Refresh is limited to scratch previews')
    report = read(output/'review.json')
    require((ROOT/report['recipe']).resolve() == recipe_path, 'Recipe does not match this preview')
    require(report['status'] == 'ready-for-review', 'Refresh needs a successfully prepared preview')
    player = output/'player'
    require(not player.is_symlink(), 'Refresh cannot follow a player symlink')
    require((player/'assets/score.json').is_file(), 'Preview score is missing')
    recipe = read(recipe_path)
    about = recipe_path.parent/recipe['about']
    require(about.is_file(), 'Preview information is missing')
    build_preview(player, recipe['piece'], about)
    print(f'Refreshed player UI: {player}; musical assets unchanged')


def stamp(seconds):
    return f'{int(seconds)//60}:{seconds%60:05.2f}'


def save_report(output, report):
    write(output/'review.json', report)
    lines = [f'# {report["id"]}: preparation review', '', f'Status: **{report["status"]}**.', '',
             'Listening and visual acceptance are separate from these automated checks.', '', '## Stages', '']
    for stage in report['stages']:
        lines.append(f'- {stage["name"]}: {stage["status"]} ({stage["seconds"]:.1f}s)')
    if report.get('error'): lines += ['', '## Failure', '', report['error']]
    if 'source' in report:
        source = report['source']
        lines += ['', '## Score completeness', '', f'{source["parts"]} parts, {source["bars"]} bars; MusicXML pitches and timing match imported events.',
                  'Ornaments retained without fabricated attacks: '+', '.join(f'{v} {k}' for k,v in Counter(o['kind'] for o in source['ornaments']).items())+'.',
                  'All ornament locations are listed in review.json. Unsupported source syntax stops preparation with the source location.']
    if 'alignment' in report:
        lines += ['', '## Passages to review', '', 'Lowest pitch-match scores are diagnostic priorities, not probabilities or proven errors.', '',
                  '| Bar | Start | End | Match score |', '| --- | --- | --- | --- |']
        for bar in report['alignment']['weakestBars']:
            lines.append(f'| {bar["measure"]} | {stamp(bar["start"])} | {stamp(bar["end"])} | {bar["similarity"]} |')
    deferred = report.get('import',{}).get('retainedTremolosForReview',[])
    if deferred:
        lines += ['', '## Notation still requiring review', '',
                  f'{len(deferred)} played occurrences of free or unsupported tremolo remain in their written form. No unsupported exact subdivisions were invented.',
                  'Every location is listed under import.retainedTremolosForReview in review.json. Resolve these before accepting the piece.']
    if 'onsets' in report:
        onset = report['onsets']; isolated = onset['isolated']
        lines += ['', f'Independent onset audit: {onset["matched"]["count"]} matched candidates, {len(onset["unmatched"])} unmatched.',
                  f'Isolated candidates: {isolated["count"]}; median absolute difference {isolated["medianAbsoluteMs"]} ms, p90 {isolated["p90AbsoluteMs"]} ms.',
                  'Heuristic matches within 120 ms are not per-note ground truth. Dense passages can match neighbouring attacks.', '',
                  '| Unmatched bar | Time |', '| --- | --- |']
        for item in onset['unmatched']:
            measure = bisect_right(report['barBeats'], item['beat']) if 'barBeats' in report else int(item['beat']//report['beatsPerBar'])+1
            lines.append(f'| {measure} | {stamp(item["time"])} |')
    lines += ['', '## Timing corrections', '', 'Edit the recipe’s reviewed_anchors file, then rebuild into a new output folder.',
              'Each entry is {"beat": <quarter-note beat from zero>, "time": <recording seconds>}. Use half-quarter beat positions and strictly increasing values.',
              'Keep this file beside the original recipe. The report records the exact corrections and input hashes used.']
    if report['status'] == 'ready-for-review':
        lines += ['', '## Open the separate preview', '', '```sh', report['previewCommand'], '```', '',
                  f'Open http://127.0.0.1:{report.get("previewPort",8054)}/. The active player is unchanged.', '',
                  'Review sparse/dense passages, ornament passages, the beginning and ending, seek in both directions, and listen through before acceptance.']
    (output/'review.md').write_text('\n'.join(lines)+'\n')


def prepare(recipe_path, output, cache, port=8054):
    require(isinstance(port,int) and 1024 <= port <= 65535, 'Invalid preview port')
    recipe_path, output, cache = recipe_path.resolve(), output.resolve(), cache.resolve()
    recipe, paths = load_recipe(recipe_path)
    claim_output(output, cache, [recipe_path, *paths.values()])
    report = dict(id=recipe['id'], recipe=os.path.relpath(recipe_path, ROOT), status='preparing', createdAt=datetime.now(timezone.utc).isoformat(),
                  beatsPerBar=recipe['piece']['beats_per_bar'], barBeats=bar_beats(recipe['piece']), stages=[])
    save_report(output, report)

    def stage(name, action):
        record = dict(name=name, status='running', seconds=0)
        report['stages'].append(record); started = time.monotonic()
        print(f'[{name}]', flush=True)
        try:
            value = action(); record['status'] = 'passed'; return value
        except Exception:
            record['status'] = 'failed'; raise
        finally:
            record['seconds'] = round(time.monotonic()-started, 2)
            save_report(output, report)

    try:
        def preflight():
            for executable in ('ffmpeg', 'ffprobe', 'node'):
                require(shutil.which(executable), f'Missing required command: {executable}')
            for font in FONTS: require(Path(font).is_file(), f'Missing preparation font: {font}')
            report['versions'] = {name: importlib.metadata.version(name) for name in
                                  ('numpy','scipy','Pillow','CairoSVG','verovio','python-ly')}
            # Import rendering dependencies now, before expensive analysis.
            import prepare_assets  # noqa: F401
            folder, module = ADAPTERS[recipe['source']['adapter']]
            sys.path.insert(0, str(ROOT/folder))
            adapter = importlib.import_module(module); adapter.validate(recipe['piece'])
            inputs = [recipe_path, paths['recording'], paths['reviewed_anchors'], paths['about'],
                      *adapter.inputs(paths['directory']),
                      *{paths['portraits']/(p['portrait']+'.png') for p in recipe['piece']['parts']}]
            for path in inputs: require(path.is_file(), f'Missing input: {path}')
            duration = float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration',
                             '-of','default=nw=1:nk=1',str(paths['recording'])]))
            require(math.isfinite(duration) and duration > 0, 'Invalid recording duration')
            report['reviewedAnchors'] = validate_anchors(paths['reviewed_anchors'],
                bar_beats(recipe['piece'])[-1], duration)
            report['inputs'] = {os.path.relpath(p, recipe_path.parent): fingerprint(p) for p in sorted(set(inputs))}
            return adapter, duration, inputs

        adapter, duration, inputs = stage('Input checks', preflight)
        prepared = output/'prepared'; assets = prepared/'assets'; player = output/'player'
        def import_score():
            adapter.import_score(prepared, paths['directory'], recipe['piece'])
            config = dict(recipe['piece'], score='display.musicxml', complete=True, lead_in=0,
                          audio=os.path.relpath(paths['recording'], assets),
                          portrait_directory=os.path.relpath(paths['portraits'], assets), audio_duration=duration)
            write(assets/'piece.json', config)
            report['source'] = getattr(adapter, 'validate_source', validate_source)(assets, config)
            report['import'] = read(assets/'import-report.json') if (assets/'import-report.json').exists() else {}
        stage('Source import and completeness', import_score)
        from prepare_notation import prepare as notation
        stage('Viewing score and engraving', lambda: getattr(adapter, 'prepare_notation', notation)(assets))
        from align_score import prepare as align
        stage('Recording alignment', lambda: align(assets/'score-events.json', paths['recording'], assets,
            bar_beats(recipe['piece'])[-1], cache/'audio', paths['reviewed_anchors'],
            recipe['piece']['beats_per_bar'], bar_beats(recipe['piece'])))
        report['alignment'] = read(assets/'alignment-report.json')
        from check_alignment import check
        stage('Independent timing audit', lambda: check(assets/'timed-notes.json', paths['recording'],
            assets/'onset-checks.json', len(recipe['piece']['parts'])))
        report['onsets'] = read(assets/'onset-checks.json')
        stage('Browser assets', lambda: subprocess.run([sys.executable, str(APP/'tools/export_assets.py'),
            str(prepared), str(player), '--cache', str(cache/'artwork')], check=True))
        from prepare_energy import prepare as energy
        stage('Recording dynamics', lambda: energy(player))
        def verify():
            report['checks'] = {}
            for name in ('patterns', 'runtime', 'dynamics', 'visual_effects'):
                target = player/'assets' if name == 'dynamics' else player/'assets/score.json'
                result = subprocess.check_output(['node', str(APP/f'verify_{name}.mjs'), str(target)], text=True)
                report['checks'][name] = json.loads(result)
            for path in inputs:
                require(fingerprint(path) == report['inputs'][os.path.relpath(path, recipe_path.parent)],
                        f'Input changed during preparation: {path}')
            report['assetRevision'] = read(player/'assets/score.json')['assetRevision']
        stage('Playback verification and input integrity', verify)
        stage('Playable preview', lambda: build_preview(player, recipe['piece'], paths['about']))
        import shlex
        report['previewPort'] = port
        report['previewCommand'] = 'python3 '+shlex.quote(os.path.relpath(player/'serve.py', ROOT))+f' --port {port} --no-open'
        report['status'] = 'ready-for-review'
    except Exception as error:
        report['status'] = 'failed'; report['error'] = f'{type(error).__name__}: {error}'
        raise
    finally:
        save_report(output, report)
    print(f'Preview ready. Review: {output/"review.md"}\n{report["previewCommand"]}', flush=True)
    return report


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('recipe', type=Path)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--cache', type=Path, default=ROOT/'scratch/preparation-cache')
    parser.add_argument('--port', type=int, default=8054, help='Port shown in the preview instructions; does not start a server')
    parser.add_argument('--refresh-player', action='store_true', help='Refresh only the UI in an existing scratch preview')
    args = parser.parse_args()
    try:
        if args.refresh_player:
            refresh_preview(args.recipe, args.output)
        else:
            prepare(args.recipe, args.output, args.cache, args.port)
    except Exception as error:
        print(f'Preparation stopped: {error}', file=sys.stderr)
        sys.exit(1)
