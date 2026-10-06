"""Check timing behavior independently of the Mendelssohn recording."""
import unittest
from pathlib import Path
import contextlib
import io
import json
import tempfile
import hashlib
import wave
from unittest.mock import patch
import numpy as np
from align_score import align_segment, score_features, prepare, find_opening, acoustic_features, STEP


class Alignment(unittest.TestCase):
    def test_high_glockenspiel_pitch_is_analyzed_and_old_cache_is_not_reused(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            audio = root/'glockenspiel-range.wav'
            rate = 22050
            times = np.arange(rate)/rate
            samples = (.4*np.sin(2*np.pi*(440*2**((103-69)/12))*times)*32767).astype('<i2')
            with wave.open(str(audio), 'wb') as out:
                out.setnchannels(1); out.setsampwidth(2); out.setframerate(rate)
                out.writeframes(samples.tobytes())
            digest = hashlib.sha256(audio.read_bytes()).hexdigest()
            # An old cache deliberately excludes the real upper note.
            np.savez(root/f'acoustic-v2-{digest[:16]}.npz', features=np.zeros((77,1)),
                     times=np.array([0]), pitches=np.arange(24,101))
            with contextlib.redirect_stdout(io.StringIO()):
                features, frame_times, pitches, actual_digest = acoustic_features(audio, root)
            self.assertEqual(actual_digest, digest)
            self.assertIn(103, pitches)
            self.assertEqual(int(pitches[np.argmax(features[:,len(frame_times)//2])]), 103)
            score, _ = score_features([dict(beat=0,duration=1,pitch=103)],1,pitches)
            self.assertEqual(score[pitches.tolist().index(103),0], 1)
            cached, cached_times, cached_pitches, _ = acoustic_features(audio, root)
            np.testing.assert_array_equal(features,cached)
            np.testing.assert_array_equal(frame_times,cached_times)
            np.testing.assert_array_equal(pitches,cached_pitches)

    def test_slow_movement_opening_uses_the_recording_tempo_scale(self):
        # A known slow, changing pitch sequence must not be fitted into the
        # old fast-movement search window (maximum .61 seconds per quarter).
        rng=np.random.default_rng(42)
        score=np.eye(12,dtype=np.float32)[:,rng.integers(0,12,48)]
        audio=np.zeros((12,1600),np.float32)
        times=np.arange(audio.shape[1])*STEP
        for index in range(score.shape[1]):
            pulse=np.exp(-((times-(.8+(index/2+.23)*1.2))/.03)**2)
            audio=np.maximum(audio,score[:,index,None]*pulse)
        quality,quarter,start=find_opening(score,audio,quarter_hint=1.2)
        self.assertGreater(quality,.95)
        self.assertAlmostEqual(quarter,1.2,delta=.025)
        self.assertAlmostEqual(start,.8,delta=.15)

    def test_known_tempo_changes_and_reviewed_boundary(self):
        durations = [5,5,6,6,4,4,5,6,5,4,6,5]
        edges = np.r_[3,3+np.cumsum(durations)]
        similarity = np.full((len(durations),80),-.5,np.float32)
        for i,(start,end) in enumerate(zip(edges,edges[1:])):
            similarity[i,start:end] = 1
        path = align_segment(similarity,3,5,forced_end=int(edges[-1]))
        np.testing.assert_array_equal(path,edges)

    def test_unpitched_silent_intervals_keep_tempo(self):
        neutral = np.full((8,80),.5,np.float32)
        np.testing.assert_array_equal(align_segment(neutral,2,5),np.arange(2,43,5))

    def test_fermata_can_hold_without_stretching_ordinary_notes(self):
        durations = [5,5,70,5,5]
        edges = np.r_[0,np.cumsum(durations)]
        similarity = np.full((5,100),-.5,np.float32)
        for i,(a,b) in enumerate(zip(edges,edges[1:])): similarity[i,a:b]=1
        path = align_segment(similarity,0,5,forced_end=90,flexible=[False,False,True,False,False])
        np.testing.assert_array_equal(path,edges)

    def test_score_features_ignore_graces_and_combine_all_parts(self):
        events = [dict(beat=0,duration=1,pitch=60,part=0),
                  dict(beat=.5,duration=.5,pitch=64,part=14),
                  dict(beat=.5,duration=0,pitch=62,grace=True)]
        features,beats=score_features(events,2,np.arange(60,65))
        self.assertEqual(features.shape,(5,4))
        self.assertEqual(features[2].sum(),0)
        self.assertGreater(features[4,1],0)
        self.assertTrue(np.all(features[:,2:]==0))

    def test_score_cannot_silently_extend_beyond_timing_coverage(self):
        with self.assertRaises(AssertionError):
            score_features([dict(beat=3,duration=2,pitch=60)],4,np.arange(60,65))

    def test_reviewed_corrections_constrain_exported_timing_and_survive_rebuild(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            events = root/'events.json'
            events.write_text(json.dumps([dict(id='n1',beat=0,duration=4,pitch=60)]))
            corrections = [{'beat':2,'time':.5}, {'beat':4,'time':1.0}]
            anchors = root/'reviewed.json'; anchors.write_text(json.dumps(corrections))
            features = np.ones((1,61), np.float32)
            with (patch('align_score.acoustic_features', return_value=(features,np.arange(61)*.02,np.array([60]),'fixture')),
                  patch('align_score.find_opening', return_value=(1,.2,0)), contextlib.redirect_stdout(io.StringIO())):
                prepare(events,root/'unused.wav',root/'first',4,root/'cache',anchors)
                prepare(events,root/'unused.wav',root/'second',4,root/'cache',anchors)
            alignment = json.loads((root/'first/alignment.json').read_text())
            self.assertEqual(next(a['time'] for a in alignment if a['beat']==2), .5)
            self.assertEqual(alignment[-1]['time'], 1.0)
            self.assertEqual((root/'first/alignment.json').read_bytes(), (root/'second/alignment.json').read_bytes())
            self.assertEqual(json.loads((root/'first/alignment-report.json').read_text())['reviewedAnchors'], corrections)
            self.assertEqual(json.loads(anchors.read_text()), corrections)


if __name__=='__main__':unittest.main(verbosity=2)
