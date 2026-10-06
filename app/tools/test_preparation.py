"""Preparation boundaries: bad inputs fail safely; musical corrections persist."""
from pathlib import Path
from copy import deepcopy
import contextlib
import io
import json
import tempfile
import unittest
from unittest.mock import patch
from PIL import Image
from export_portraits import prepare_portraits

from prepare_piece import (ROOT, load_recipe, claim_output, validate_anchors,
                           validate_source, build_preview, refresh_preview, prepare)


class Preparation(unittest.TestCase):
    def test_blank_diagnostic_portraits_need_explicit_missing_marker(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            Image.new('RGBA',(8,8)).save(root/'blank.png')
            part = dict(name='Harp',portrait='blank',clef='G')
            with self.assertRaisesRegex(ValueError,'Empty portrait'):
                prepare_portraits([part],root,[(0,50)])
            part['portrait_missing'] = True
            frames = prepare_portraits([part],root,[(0,50)])[0]
            self.assertEqual(len(frames),17)
            self.assertTrue(all(im.size==(1,1) and im.getbbox() is None for im in frames))

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()
        self.recipe = json.loads((ROOT/'source/mendelssohn-octet/finale/recipe.json').read_text())

    def write(self, name, value):
        path = self.root/name
        path.write_text(json.dumps(value))
        return path

    def test_recipe_paths_are_relative_to_recipe_not_process(self):
        recipe, paths = load_recipe(self.write('recipe.json', self.recipe))
        self.assertEqual(paths['recording'], (self.root/'../assets/performance.ogg').resolve())
        self.assertEqual(len(recipe['piece']['parts']), 8)

    def test_unsupported_adapter_or_invalid_part_fails_before_build(self):
        for mutate in [lambda r: r['source'].update(adapter='arbitrary-musicxml'),
                       lambda r: r['piece']['parts'][0].update(color='yellow'),
                       lambda r: r['piece'].update(beats_per_bar=3.3)]:
            recipe = deepcopy(self.recipe); mutate(recipe)
            with self.assertRaises(ValueError): load_recipe(self.write('recipe.json', recipe))

    def test_existing_output_and_source_are_never_overwritten(self):
        out = self.root/'output'; out.mkdir(); sentinel = out/'keep.txt'; sentinel.write_text('accepted')
        with self.assertRaises(ValueError): claim_output(out, self.root/'cache', [])
        self.assertEqual(sentinel.read_text(), 'accepted')
        for protected in [ROOT/'app', ROOT/'source/mendelssohn-octet/finale', ROOT]:
            with self.assertRaises(ValueError): claim_output(protected, self.root/'cache', [])

    def test_cache_cannot_write_into_source_or_output(self):
        for cache in [ROOT/'app/.build', self.root/'output/cache', ROOT/'source/cache']:
            with self.assertRaises(ValueError): claim_output(self.root/'output', cache, [])

    def test_reviewed_anchors_are_exactly_preserved(self):
        anchors = [{'beat':0,'time':.04}, {'beat':16.5,'time':3.72}, {'beat':1716,'time':375.9}]
        path = self.write('anchors.json', anchors); before = path.read_bytes()
        self.assertEqual(validate_anchors(path, 1716, 376.63), anchors)
        self.assertEqual(path.read_bytes(), before)

    def test_bad_anchor_order_grid_or_recording_bounds_is_rejected(self):
        for anchors in [[{'beat':1,'time':3},{'beat':1,'time':4}],
                        [{'beat':2,'time':4},{'beat':3,'time':2}],
                        [{'beat':.25,'time':1}], [{'beat':4,'time':11}],
                        [{'beat':float('nan'),'time':2}]]:
            with self.assertRaises(ValueError): validate_anchors(self.write('anchors.json', anchors), 8, 10)

    def source_fixture(self):
        (self.root/'source-score.musicxml').write_text('''<score-partwise><part><measure number="1">
          <attributes><divisions>4</divisions></attributes>
          <note id="n1"><pitch><step>C</step><octave>4</octave></pitch><duration>16</duration></note>
          </measure></part></score-partwise>''')
        self.write('source-events.json', [dict(id='n1', part=0, beat=0, duration=4, pitch=60)])
        self.write('rests.json', [])
        return dict(parts=[{'name':'Test'}], bars=1, beats_per_bar=4)

    def test_source_validator_catches_pitch_and_duration_loss(self):
        piece = self.source_fixture()
        self.assertEqual(validate_source(self.root, piece)['events'], 1)
        for field, value in [('pitch',61), ('duration',2)]:
            events = [dict(id='n1', part=0, beat=0, duration=4, pitch=60)]; events[0][field]=value
            self.write('source-events.json', events)
            with self.assertRaises(ValueError): validate_source(self.root, piece)

    def test_failed_preflight_leaves_a_failure_report_not_a_playable_preview(self):
        path = self.write('recipe.json', self.recipe)
        with patch('prepare_piece.shutil.which', return_value=None), contextlib.redirect_stdout(io.StringIO()):
            with self.assertRaises(ValueError): prepare(path, self.root/'output', self.root/'cache')
        report = json.loads((self.root/'output/review.json').read_text())
        self.assertEqual(report['status'], 'failed')
        self.assertEqual(report['stages'][0]['status'], 'failed')
        self.assertIn('ffmpeg', report['error'])
        self.assertFalse((self.root/'output/player/index.html').exists())

    def test_preview_uses_piece_metadata_and_copies_runtime_without_touching_app(self):
        player = self.root/'player'; player.mkdir()
        about = self.root/'about.html'; about.write_text('<details class="credits"><summary>Other performance</summary></details>')
        before = {name: (ROOT/'app'/name).read_bytes() for name in ('index.html', 'player.html', 'pieces/mendelssohn-octet/index.html')}
        build_preview(player, dict(title='Another <piece>', composer='Another composer'), about)
        result = (player/'index.html').read_text()
        self.assertIn('Another &lt;piece&gt;', result)
        self.assertIn('Other performance', result)
        self.assertNotIn('Mendelssohn', result)
        self.assertNotIn('og:image', result)
        self.assertNotIn('twitter:image', result)
        self.assertNotIn('rel="canonical"', result)
        self.assertNotIn('social-preview:', result)
        self.assertNotIn('data-assets=', result)
        self.assertNotIn('data-default-background=', result)
        self.assertNotIn('data-score-fit=', result)
        self.assertIn('<body data-local-preview>', result)
        self.assertIn('href="https://playmosso.com/feedback/"', result)
        self.assertNotIn('src="../../', result)
        self.assertNotIn('href="../../', result)
        self.assertTrue((player/'patterns.mjs').exists())
        self.assertTrue((player/'information-panel.mjs').exists())
        self.assertTrue((player/'background.mjs').exists())
        for background in (ROOT/'app/backgrounds').glob('*.webp'):
            self.assertEqual((player/'backgrounds'/background.name).read_bytes(), background.read_bytes())
        self.assertTrue((player/'theme.css').exists())
        self.assertTrue((player/'signup.css').exists())
        self.assertIn('href="signup.css?', result)
        self.assertIn('data-beehiiv-form=', result)
        self.assertNotIn('Follow the first idea', result)
        self.assertEqual(result.count('<!-- piece-information:start -->'), 1)
        self.assertIn('id="stage"', result)
        self.assertIn('href="brand/mosso-bloom.png"', result)
        self.assertEqual((player/'brand/mosso-bloom.png').read_bytes(),
                         (ROOT/'app/brand/mosso-bloom.png').read_bytes())
        for name, contents in before.items():
            self.assertEqual((ROOT/'app'/name).read_bytes(), contents)

    def test_piece_scene_is_available_without_changing_other_players(self):
        player = self.root/'player'; player.mkdir()
        about = self.root/'about.html'; about.write_text('<p>Performance</p>')
        template = ROOT/'app/pieces/mendelssohn-octet/index.html'
        before = template.read_bytes()
        build_preview(player, dict(title='Film', default_background='jurassic-golden-lakeshore',
                                   default_background_label='Lake & light'), about)
        result = (player/'index.html').read_text()
        self.assertIn('data-default-background="jurassic-golden-lakeshore"', result)
        self.assertEqual(result.count('data-background="jurassic-golden-lakeshore"'), 1)
        self.assertIn('>Lake &amp; light</button>', result)
        self.assertEqual(before, template.read_bytes())
        for invalid in ('../jurassic-golden-lakeshore', 'scene-that-does-not-exist'):
            with self.assertRaisesRegex(ValueError, 'Unsupported default background'):
                build_preview(player, dict(title='Film', default_background=invalid), about)

    def test_refresh_preserves_assets_and_rejects_the_wrong_recipe(self):
        output = self.root/'scratch/preview'; player = output/'player'
        (player/'assets').mkdir(parents=True)
        score = player/'assets/score.json'; score.write_text('{"assetRevision":"keep"}')
        recording = player/'assets/performance.m4a'; recording.write_bytes(b'original recording')
        recipe = self.write('recipe.json', {'piece': {'title':'Review piece', 'default_background':'amber-auditorium', 'score_fit':'height'}, 'about':'about.html'})
        (self.root/'about.html').write_text('<p>Correct performance credits</p>')
        (output/'review.json').write_text(json.dumps({'recipe':'recipe.json','status':'ready-for-review'}))
        with patch('prepare_piece.ROOT', self.root), contextlib.redirect_stdout(io.StringIO()):
            refresh_preview(recipe, output)
            refresh_preview(recipe, output)
            with self.assertRaises(ValueError): refresh_preview(self.root/'wrong.json', output)
            with self.assertRaises(ValueError): refresh_preview(recipe, self.root/'app')
        self.assertEqual(score.read_text(), '{"assetRevision":"keep"}')
        self.assertIn('data-default-background="amber-auditorium"', (player/'index.html').read_text())
        self.assertEqual(recording.read_bytes(), b'original recording')
        self.assertIn('Correct performance credits', (player/'index.html').read_text())
        self.assertEqual((player/'player-sharing.mjs').read_bytes(), (ROOT/'app/player-sharing.mjs').read_bytes())
        result = (player/'index.html').read_text()
        self.assertEqual(result.count('data-score-fit="height"'), 1)
        self.assertEqual(result.count('id="score-attribution"'), 1)
        self.assertLess(result.index('id="score-attribution"'), result.index('class="transport"'))
        for required in ('id="play"', 'id="seek"', 'id="volume"', 'id="fullscreen"', 'id="piece-panel"'):
            self.assertIn(required, result)
        self.assertEqual((player/'score-view.mjs').read_bytes(), (ROOT/'app/score-view.mjs').read_bytes())


if __name__ == '__main__': unittest.main(verbosity=2)
