import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class TestosteroneWadaTest(unittest.TestCase):
    def test_both_annual_lists_cover_all_forms_and_are_dated(self):
        names = ("testosterone", "testosterone-enanthate", "testosterone-cypionate",
                 "testosterone-propionate", "testosterone-undecanoate")
        for name in names:
            with self.subTest(substance=name):
                substance = json.loads((ROOT / "data/substances" / (name + ".json")).read_text())
                statuses = {item["id"]: item for item in substance["regulatory"]}
                for year in (2026, 2027):
                    status = statuses[f"wada-{year}"]
                    self.assertEqual(status["status"], "prohibited")
                    self.assertEqual(status["effective_date"], f"{year}-01-01")
                    self.assertIn(f"wada-{year}-prohibited-list", status["source_ids"])
                    self.assertIn("exogenously", status["conditions"].lower())
                self.assertIn("wada-2025-testosterone-tue-guidance", statuses["wada-2026"]["source_ids"])
                translation = json.loads((ROOT / "translations/en" / (name + ".json")).read_text())
                section = next(s for s in translation["sections"] if s["id"] == "regulatory-status")
                self.assertIn("{ref:wada-2027-prohibited-list}", section["text"])
                self.assertIn("1 January 2027", section["text"])


if __name__ == "__main__":
    unittest.main()
