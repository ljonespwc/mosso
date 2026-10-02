"""Check timing behavior independently of the Mendelssohn recording."""
import unittest
import numpy as np
from align_score import align_segment, score_features


class Alignment(unittest.TestCase):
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


if __name__=='__main__':unittest.main(verbosity=2)
