from __future__ import annotations

import unittest

from evaluation.harness.layout import build_canonical_text_boxes
from evaluation.harness.layout import deduplicate_text_boxes
from evaluation.harness.layout import reference_free_alignment
from evaluation.harness.layout import reference_free_overlap


def _word(
    x0: float, y0: float, x1: float, y1: float, text: str
) -> tuple[float, float, float, float, str, int, int, int]:
    return (x0, y0, x1, y1, text, 0, 0, 0)


class LayoutSmokeTests(unittest.TestCase):
    def test_reference_free_formulas_are_unchanged(self) -> None:
        overlap_boxes = [(0, 0, 2, 2), (1, 0, 3, 2), (0, 2, 2, 4)]
        self.assertAlmostEqual(reference_free_overlap(overlap_boxes), 1 / 3)

        alignment_boxes = [(0, 0, 2, 2), (0, 1, 2, 3), (2, 0, 4, 2)]
        self.assertEqual(reference_free_alignment(alignment_boxes, 4, 4), 0.0)

    def test_same_visual_line_fragments_merge(self) -> None:
        boxes = build_canonical_text_boxes(
            [_word(0, 0, 12, 10, "left"), _word(14, 0.2, 30, 10.2, "right")]
        )
        self.assertEqual(boxes, [[0.0, 0.0, 30.0, 10.2]])

    def test_two_columns_remain_separate(self) -> None:
        boxes = build_canonical_text_boxes(
            [
                _word(0, 0, 20, 10, "left-1"),
                _word(100, 0, 120, 10, "right-1"),
                _word(0, 15, 20, 25, "left-2"),
                _word(100, 15, 120, 25, "right-2"),
            ]
        )
        self.assertEqual(boxes, [[0.0, 0.0, 20.0, 25.0], [100.0, 0.0, 120.0, 25.0]])

    def test_near_duplicate_box_is_kept_once(self) -> None:
        boxes = deduplicate_text_boxes(
            [(0, 0, 20, 10), (0.1, 0.1, 20.1, 10.1), (40, 0, 60, 10)],
            median_line_height=10,
        )
        self.assertEqual(len(boxes), 2)
        self.assertIn([40.0, 0.0, 60.0, 10.0], boxes)


if __name__ == "__main__":
    unittest.main()
