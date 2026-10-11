import copy
import re
import unittest

from scripts.update_release import FORMULA, update_formula


class UpdateReleaseTests(unittest.TestCase):
    def setUp(self):
        self.original = FORMULA.read_text()
        # Keep fixtures independent of the version currently in the formula.
        self.original = re.sub(r'v\d+\.\d+\.\d+', 'v2.6.4', self.original)
        self.release = {
            "tag_name": "v2.6.5", "draft": False, "prerelease": False,
            "assets": [
                {"name": f"easytier-macos-{arch}-v2.6.5.zip", "state": "uploaded",
                 "size": 100, "digest": "sha256:" + digest * 64}
                for arch, digest in (("aarch64", "a"), ("x86_64", "b"))
            ],
        }

    def test_updates_both_architectures_and_preserves_installation(self):
        updated = update_formula(self.original, self.release)
        self.assertIn('/v2.6.5/', updated)
        self.assertIn('-v2.6.5.zip', updated)
        self.assertRegex(updated, 'arm: +"' + "a" * 64 + '"')
        self.assertRegex(updated, 'intel: +"' + "b" * 64 + '"')
        self.assertEqual(self.original.split("  livecheck do", 1)[1], updated.split("  livecheck do", 1)[1])

    def test_same_or_older_release_is_a_noop(self):
        for tag in ("v2.6.4", "v2.6.3"):
            self.release["tag_name"] = tag
            self.assertEqual(update_formula(self.original, self.release), self.original)

    def test_incomplete_release_is_rejected(self):
        self.release["assets"].pop()
        with self.assertRaises(KeyError):
            update_formula(self.original, self.release)

    def test_bad_asset_is_rejected(self):
        for key, value in (("state", "new"), ("size", 0), ("digest", None), ("digest", "sha256:bad")):
            with self.subTest(key=key, value=value):
                release = copy.deepcopy(self.release)
                release["assets"][1][key] = value
                with self.assertRaises(ValueError):
                    update_formula(self.original, release)

    def test_unstable_release_is_rejected(self):
        for key, value in (("draft", True), ("prerelease", True), ("tag_name", "nightly")):
            release = copy.deepcopy(self.release)
            release[key] = value
            with self.assertRaises(ValueError):
                update_formula(self.original, release)

    def test_changed_formula_layout_is_rejected(self):
        with self.assertRaises(ValueError):
            update_formula(self.original.replace("    intel:", "    linux:"), self.release)


if __name__ == "__main__":
    unittest.main()
