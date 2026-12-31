"""Check the portable skill package without installing it or using the network."""
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = ROOT / "skills" / "riken-skills"
ENTRY = PACKAGE / "SKILL.md"


class SkillPackage(unittest.TestCase):
    def test_single_entry(self):
        self.assertEqual(list(ROOT.rglob("SKILL.md")), [ENTRY])
        front = ENTRY.read_text(encoding="utf-8").split("---\n", 2)
        self.assertEqual(len(front), 3)
        self.assertEqual(front[0], "")
        self.assertIn("name: " + PACKAGE.name, front[1].splitlines())
        self.assertRegex(front[1], r"(?m)^description: .+")
        ui = (PACKAGE / "agents/openai.yaml").read_text(encoding="utf-8")
        self.assertIn("$" + PACKAGE.name, ui)

    def test_local_references(self):
        linked = set()
        for path in [ROOT / "README.md", *PACKAGE.rglob("*.md")]:
            for link in re.findall(r"\]\(([^)]+)\)", path.read_text(encoding="utf-8")):
                target = (path.parent / link).resolve()
                boundary = ROOT if path.parent == ROOT else PACKAGE
                self.assertTrue(target.is_relative_to(boundary), (path, link))
                self.assertTrue(target.is_file() or (boundary == ROOT and target == PACKAGE), (path, link))
                if path == ENTRY:
                    linked.add(target)
        self.assertEqual(linked, set((PACKAGE / "references").rglob("*.md")))

    def test_candidates_mirror_active(self):
        refs = PACKAGE / "references"
        index = (refs / "candidates/INDEX.md").read_text(encoding="utf-8")
        active = {path.name for path in (refs / "active").glob("*.md")}
        self.assertTrue(active)
        mirrored = set(re.findall(r"(?m)^\|[^|]+\| +([\w-]+\.md) +\|", index))
        self.assertEqual(mirrored, active)


if __name__ == "__main__":
    unittest.main()
