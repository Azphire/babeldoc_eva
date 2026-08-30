from __future__ import annotations

import math
import unittest

from evaluation.harness.layout import reference_free_alignment
from evaluation.harness.layout import reference_free_overlap


class StrictLayoutFormulaTests(unittest.TestCase):
    def test_three_box_overlap_divides_only_by_n(self) -> None:
        boxes = [(0, 0, 2, 2), (1, 0, 3, 2), (0, 2, 2, 4)]
        # Ordered directed overlap ratios sum to 1.0; strict formula divides by N=3.
        self.assertAlmostEqual(reference_free_overlap(boxes), 1 / 3)

    def test_alignment_takes_each_elements_best_of_six_axes(self) -> None:
        boxes = [(0, 0, 2, 2), (0, 1, 2, 3), (2, 0, 4, 2)]
        # Every element shares at least one exact axis with a peer, so its best cost is 0.
        self.assertEqual(reference_free_alignment(boxes, 4, 4), 0.0)

    def test_text_and_image_boxes_both_enter_n_and_pairs(self) -> None:
        text_box = (0, 0, 2, 2)
        image_box = (1, 0, 3, 2)
        self.assertAlmostEqual(reference_free_overlap([text_box, image_box]), 0.5)
        self.assertAlmostEqual(
            reference_free_alignment([text_box, image_box], 4, 4),
            0.0,
        )

    def test_empty_and_singleton_contract(self) -> None:
        self.assertIsNone(reference_free_overlap([]))
        self.assertEqual(reference_free_overlap([(0, 0, 1, 1)]), 0.0)
        self.assertIsNone(reference_free_alignment([(0, 0, 1, 1)], 2, 2))


if __name__ == "__main__":
    unittest.main()
