from __future__ import annotations

import math
import unittest

from evaluation.e01 import atomic_result
from evaluation.e01.aggregate import validate_results
from evaluation.e01.continuity import seam_output_completeness
from evaluation.e01.pdf_metrics import alignment_mean
from evaluation.e01.pdf_metrics import directed_overlap_mean
from evaluation.e01.pdf_metrics import rectangle_iou
from evaluation.e01.terminology import ltcr_pair_counts


class MinimalMetricTests(unittest.TestCase):
    def test_two_rectangle_hand_calculation(self) -> None:
        boxes = [(0, 0, 2, 2), (1, 0, 3, 2)]
        self.assertAlmostEqual(directed_overlap_mean(boxes), 0.5)
        self.assertAlmostEqual(
            alignment_mean(boxes, page_width=4, page_height=4),
            -math.log(0.75) / 2,
        )
        self.assertAlmostEqual(rectangle_iou(*boxes), 1 / 3)

    def test_positive_seam_complete_and_incomplete(self) -> None:
        self.assertEqual(seam_output_completeness(["tail", "head"], ["tail", "head"]), (1, 2, 2))
        self.assertEqual(seam_output_completeness(["tail", "head"], ["tail"]), (0, 1, 2))

    def test_three_occurrence_cross_page_ltcr(self) -> None:
        occurrences = [
            {"page": 1, "translation": "Alpha", "reliable": True},
            {"page": 2, "translation": "Alpha", "reliable": True},
            {"page": 2, "translation": "Beta", "reliable": True},
        ]
        self.assertEqual(ltcr_pair_counts(occurrences, cross_page=True, english=True), (1, 2))

    def test_valid_and_missing_field_result_files(self) -> None:
        valid = {
            "results": [
                atomic_result(
                    "conservation.page_count",
                    "doc",
                    "document",
                    "SCORED",
                    1,
                )
            ]
        }
        self.assertEqual(validate_results(valid), [])
        invalid = {"results": [{key: value for key, value in valid["results"][0].items() if key != "status"}]}
        self.assertTrue(validate_results(invalid))


if __name__ == "__main__":
    unittest.main()
