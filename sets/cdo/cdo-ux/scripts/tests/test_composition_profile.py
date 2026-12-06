"""Tests for composition-profile.yaml — run with the cdo-ux unittest suite."""
import unittest
from pathlib import Path

import yaml

ASSETS = Path(__file__).parent.parent.parent / "assets"


class TestCompositionProfile(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.profile = yaml.safe_load((ASSETS / "composition-profile.yaml").read_text(encoding="utf-8"))
        cls.direction_map = yaml.safe_load((ASSETS / "direction-map.yaml").read_text(encoding="utf-8"))

    def test_direction_map_points_at_profile(self):
        self.assertEqual(
            self.direction_map["policy"]["composition_profile"],
            "assets/composition-profile.yaml",
        )
        gates = self.direction_map["quality_gates"]["before_build"]
        self.assertIn("composition_profile_applied", gates)
        self.assertIn("layout_coordinates_locked", gates)

    def test_grid_constants_are_precise(self):
        constants = self.profile["constants"]
        self.assertAlmostEqual(constants["phi"], 1.61803398875)
        self.assertAlmostEqual(constants["inv_phi"], 1 / constants["phi"], places=9)
        self.assertAlmostEqual(constants["inv_phi_squared"], 1 / (constants["phi"] ** 2), places=9)
        self.assertEqual(constants["phi_grid"], [0.381966, 0.618034])
        self.assertEqual(constants["optical_center"], [0.5, 0.46])

    def test_anchor_fractions_stay_inside_frame(self):
        for name, value in self.profile["anchors"].items():
            if not isinstance(value, list):
                continue
            self.assertEqual(len(value), 2, name)
            self.assertTrue(all(0 <= n <= 1 for n in value), name)

    def test_ratio_profiles_and_recipes_are_complete(self):
        expected = {
            "wide": (1920, 1080, "hero_split"),
            "square": (1080, 1080, "hero_split"),
            "vertical": (1080, 1920, "vertical_stack"),
        }
        anchors = set(self.profile["anchors"])
        for ratio, (width, height, default_recipe) in expected.items():
            with self.subTest(ratio=ratio):
                profile = self.profile["ratio_profiles"][ratio]
                self.assertEqual(profile["frame"], {"width": width, "height": height})
                self.assertEqual(profile["default_recipe"], default_recipe)
                self.assertIn(default_recipe, profile["recipes"])
                self.assertIn("safe_inset", profile)
                for recipe in profile["recipes"].values():
                    self.assertIn("system", recipe)
                    roles = [v for k, v in recipe.items() if k not in {"system"}]
                    dynamic = {"dynamic_aspect", "dynamic_aspect_mirror"}
                    for role_anchor in roles:
                        self.assertTrue(role_anchor in anchors or role_anchor in dynamic, role_anchor)

    def test_vertical_social_conservative_box_is_present(self):
        vertical = self.profile["ratio_profiles"]["vertical"]
        inset = vertical["platform_social"]["conservative_text_inset"]
        self.assertEqual(inset, {"left": 0.111, "right": 0.278, "top": 0.125, "bottom": 0.344})

    def test_spacing_scale_is_monotonic(self):
        scale = list(self.profile["spacing"]["scale_u"].values())
        self.assertEqual(scale, sorted(scale))
        self.assertEqual(scale[:6], [1, 2, 3, 5, 8, 13])


if __name__ == "__main__":
    unittest.main()
