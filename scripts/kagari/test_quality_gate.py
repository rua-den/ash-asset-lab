"""Synthetic gate regressions; run with python -I scripts/kagari/test_quality_gate.py."""
import importlib.util
from pathlib import Path
import unittest

spec = importlib.util.spec_from_file_location("quality_gate", Path(__file__).with_name("quality_gate.py"))
gate = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gate)


def evidence():
    names = [f"clip_{n}" for n in range(gate.CLIPS)]
    build = {"errors": [], "skeleton_unchanged_in_blender": True,
             "triangles_costume": 21000, "triangles_body_remaining": 7000,
             "triangles_eyes_brows": 1000, "clips": names}
    audit = {
        "weights": {o: {"verts": 100, "unweighted": 0, "max_influences": 2} for o in gate.OBJECTS},
        "images": [{"name": "cloth", "size": [512, 512], "has_data": True}],
        "clipping_pct_verts_inside_body_max_over_12_samples": {
            n: {o: 2.0 for o in gate.OBJECTS} for n in names},
        "clipping_sample_counts": {n: 12 for n in names},
        "clipping_worst_frames": {n: {o: 5 for o in gate.OBJECTS} for n in names},
        "clipping_tolerance_m": 0.003, "clipping_max_nearest_distance_m": 0.12,
    }
    rig = {"valid": True, "skeleton": {
        "original_joints": 65, "exported_joints": 65, "missing": [], "extra": [],
        "parent_mismatch": [], "position_drift_over_tol": []},
        "animations": {"clips": 45, "channels": 8775, "bad_targets": 0,
                       "targets_not_in_original_skeleton": []}}
    return build, audit, rig


class QualityGateTests(unittest.TestCase):
    def test_pass_is_not_gold_master(self):
        result = gate.evaluate(*evidence())
        self.assertTrue(result["technical_candidate_pass"])
        self.assertFalse(result["gold_master_approved"])
        self.assertEqual(result["triangles"], 29000)

    def test_tunic_threshold(self):
        b, a, r = evidence()
        row = a["clipping_pct_verts_inside_body_max_over_12_samples"]["clip_0"]
        row["K_TunicPanels"] = 5.0
        self.assertTrue(gate.evaluate(b, a, r)["technical_candidate_pass"])
        row["K_TunicPanels"] = 5.01
        self.assertFalse(gate.evaluate(b, a, r)["technical_candidate_pass"])

    def test_missing_clip(self):
        b, a, r = evidence()
        del a["clipping_pct_verts_inside_body_max_over_12_samples"]["clip_0"]
        self.assertFalse(gate.evaluate(b, a, r)["technical_candidate_pass"])

    def test_bad_weight(self):
        b, a, r = evidence()
        a["weights"]["K_TunicPanels"]["max_influences"] = 5
        self.assertFalse(gate.evaluate(b, a, r)["technical_candidate_pass"])

    def test_missing_texture(self):
        b, a, r = evidence()
        a["images"][0]["has_data"] = False
        self.assertFalse(gate.evaluate(b, a, r)["technical_candidate_pass"])

    def test_extra_joint(self):
        b, a, r = evidence()
        r["skeleton"]["extra"] = ["unexpected"]
        self.assertFalse(gate.evaluate(b, a, r)["technical_candidate_pass"])

    def test_triangle_budget(self):
        b, a, r = evidence()
        b["triangles_costume"] = 40000
        self.assertFalse(gate.evaluate(b, a, r)["technical_candidate_pass"])

    def test_nonfinite_metric(self):
        b, a, r = evidence()
        a["clipping_pct_verts_inside_body_max_over_12_samples"]["clip_0"]["K_TunicPanels"] = float("nan")
        self.assertFalse(gate.evaluate(b, a, r)["technical_candidate_pass"])

    def test_no_audit(self):
        b, _, r = evidence()
        self.assertFalse(gate.evaluate(b, {}, r)["technical_candidate_pass"])


if __name__ == "__main__":
    unittest.main()
