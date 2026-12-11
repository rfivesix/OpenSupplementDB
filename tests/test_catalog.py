import hashlib
import json
from pathlib import Path
import shutil
import sqlite3
import tempfile
import unittest

from opensupplementdb.build import build_catalog
from opensupplementdb.catalog import CatalogError, load_catalog

ROOT = Path(__file__).resolve().parents[1]


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value), encoding="utf-8")


class CatalogTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        shutil.copytree(ROOT / "schema", self.root / "schema")
        for path in [
            "data/substances",
            "data/sources",
            "data/comments",
            "translations/en",
        ]:
            (self.root / path).mkdir(parents=True)

    def source(self):
        return {
            "id": "example-study",
            "type": "randomized_trial",
            "title": "Example",
            "authors": ["Example Author"],
            "year": 2025,
            "url": "https://example.org/study",
            "publication_status": "published",
            "doi": "10.1234/example",
        }

    def substance(self):
        return {
            "id": "example-substance",
            "status": "published",
            "types": ["drug", "peptide"],
            "classification_tags": ["performance_enhancing_drug", "peptide"],
            "content_revision": 1,
            "created_at": "2026-01-01",
            "updated_at": "2026-01-02",
            "tracking": {"enabled": True, "units": ["mg"]},
            "regulatory": [
                {
                    "id": "example-sports-rule",
                    "domain": "sport",
                    "authority": "Example federation",
                    "jurisdiction": "Example sport",
                    "status": "conditional",
                    "conditions": "Subject to the applicable rules.",
                    "effective_date": "2026-01-01",
                    "last_checked": "2026-01-02",
                    "source_ids": ["example-study"],
                }
            ],
        }

    def translation(self, language="en"):
        return {
            "substance_id": "example-substance",
            "language": language,
            "based_on_content_revision": 1,
            "translation_status": (
                "human_reviewed" if language == "en" else "machine_translated"
            ),
            "name": "Example",
            "short_description": "Example description",
            "sections": [
                {
                    "id": "effects",
                    "kind": "effects",
                    "heading": "Effects",
                    "text": "Example finding. {ref:example-study}",
                    "evidence_certainty": "not_assessed",
                    "last_reviewed": "2026-01-02",
                }
            ],
        }

    def populate(self):
        write_json(self.root / "data/sources/example-study.json", self.source())
        write_json(
            self.root / "data/substances/example-substance.json", self.substance()
        )
        write_json(
            self.root / "translations/en/example-substance.json", self.translation()
        )

    def test_recommendation_requires_valid_sources_and_review_metadata(self):
        self.populate()
        substance = self.substance()
        review = {"status": "unreviewed", "reviewer": None, "reviewed_at": None}
        recommendation = {
            "id": "example", "version": 1, "population": "Adults",
            "purpose": "Example", "method": "per_kg_body_weight",
            "amount": 0.1, "unit": "g", "frequency": "daily",
            "jurisdictions": [], "conditions": "Draft only",
            "source_ids": ["example-study"], "clinical_review": dict(review),
            "legal_review": dict(review),
        }
        substance["recommendations"] = [recommendation]
        path = self.root / "data/substances/example-substance.json"
        write_json(path, substance)
        self.assertEqual(load_catalog(self.root)["substance"][0]["recommendations"][0]["amount"], 0.1)
        recommendation["source_ids"] = ["missing"]
        write_json(path, substance)
        with self.assertRaises(CatalogError):
            load_catalog(self.root)
        recommendation["source_ids"] = ["example-study"]
        recommendation["clinical_review"]["status"] = "approved"
        write_json(path, substance)
        with self.assertRaises(CatalogError):
            load_catalog(self.root)
        approved = {"status": "approved", "reviewer": "Reviewer", "reviewed_at": "2026-01-02"}
        recommendation["clinical_review"] = approved
        recommendation["legal_review"] = approved
        write_json(path, substance)
        with self.assertRaises(CatalogError):
            load_catalog(self.root)
        recommendation["jurisdictions"] = ["DE"]
        write_json(path, substance)
        load_catalog(self.root)

    def test_source_unknown_year_is_preserved_and_invalid_year_rejected(self):
        self.populate()
        source = self.source()
        source["year"] = None
        write_json(self.root / "data/sources/example-study.json", source)
        self.assertIsNone(load_catalog(self.root)["source"][0]["year"])
        output = self.root / "out"
        build_catalog(self.root, output, "test", "https://example.org/test")
        with sqlite3.connect(output / "opensupplementdb.sqlite") as db:
            record = db.execute("SELECT record_json FROM sources WHERE id = ?", ("example-study",)).fetchone()
            self.assertIsNone(json.loads(record[0])["year"])
        source["year"] = "unknown"
        write_json(self.root / "data/sources/example-study.json", source)
        with self.assertRaises(CatalogError):
            load_catalog(self.root)

    def test_empty_catalog_builds_valid_database_and_manifest(self):
        output = self.root / "out"
        manifest = build_catalog(
            self.root, output, "test-commit", "https://example.org/releases/test-commit"
        )
        self.assertEqual(manifest["substance_count"], 0)
        self.assertEqual(
            manifest["sha256"],
            hashlib.sha256(
                (output / "opensupplementdb.sqlite").read_bytes()
            ).hexdigest(),
        )
        with sqlite3.connect(output / "opensupplementdb.sqlite") as db:
            self.assertEqual(
                db.execute("SELECT COUNT(*) FROM substances").fetchone()[0], 0
            )
            self.assertEqual(db.execute("PRAGMA integrity_check").fetchone()[0], "ok")
            self.assertEqual(db.execute("PRAGMA foreign_key_check").fetchall(), [])
        self.assertEqual(
            json.loads((output / "schema.json").read_text())["schema_version"], 2
        )

    def test_published_fixture_builds_references_and_regulatory_records(self):
        self.populate()
        substance = self.substance()
        substance["legacy_ids"] = ["old-substance"]
        substance["nutrient_mappings"] = [
            {
                "system": "example",
                "code": "x",
                "unit": "mg",
                "basis": "direct",
                "source_ids": ["example-study"],
            }
        ]
        write_json(self.root / "data/substances/example-substance.json", substance)
        write_json(
            self.root / "translations/de/example-substance.json", self.translation("de")
        )
        write_json(
            self.root / "data/comments/note-one.json",
            {
                "id": "note-one",
                "substance_id": "example-substance",
                "section_id": "effects",
                "kind": "research_note",
                "text": "Example note",
                "author": "Contributor",
                "created_at": "2026-01-02",
                "status": "open",
                "source_ids": ["example-study"],
            },
        )
        output = self.root / "out"
        build_catalog(self.root, output, "test", "https://example.org/releases/test")
        with sqlite3.connect(output / "opensupplementdb.sqlite") as db:
            self.assertEqual(
                db.execute("SELECT type FROM substance_types ORDER BY type").fetchall(),
                [("drug",), ("peptide",)],
            )
            self.assertEqual(
                db.execute(
                    "SELECT authority, status FROM regulatory_statuses"
                ).fetchone(),
                ("Example federation", "conditional"),
            )
            self.assertEqual(
                db.execute("SELECT source_id FROM regulatory_sources").fetchone()[0],
                "example-study",
            )
            self.assertEqual(
                db.execute("SELECT COUNT(*) FROM section_sources").fetchone()[0], 2
            )
            self.assertEqual(
                db.execute("SELECT COUNT(*) FROM editorial_comments").fetchone()[0], 1
            )
            self.assertEqual(
                db.execute(
                    "SELECT legacy_id, substance_id FROM substance_id_aliases"
                ).fetchone(),
                ("old-substance", "example-substance"),
            )
            self.assertEqual(
                db.execute("SELECT source_id FROM nutrient_mapping_sources").fetchone()[
                    0
                ],
                "example-study",
            )
            self.assertEqual(
                db.execute("SELECT source_id FROM comment_sources").fetchone()[0],
                "example-study",
            )

    def test_conflicting_legacy_ids_rejected(self):
        self.populate()
        substance = self.substance()
        substance["legacy_ids"] = ["example-substance"]
        write_json(self.root / "data/substances/example-substance.json", substance)
        with self.assertRaisesRegex(CatalogError, "conflicting legacy ID"):
            load_catalog(self.root)

    def test_draft_is_valid_but_not_published(self):
        record = self.substance()
        record.update(status="draft", regulatory=[])
        write_json(self.root / "data/substances/example-substance.json", record)
        output = self.root / "out"
        self.assertEqual(
            build_catalog(
                self.root, output, "test", "https://example.org/releases/test"
            )["substance_count"],
            0,
        )

    def test_published_requires_current_english(self):
        record = self.substance()
        record["regulatory"] = []
        write_json(self.root / "data/substances/example-substance.json", record)
        with self.assertRaisesRegex(CatalogError, "current English"):
            load_catalog(self.root)

    def test_ai_generated_source_builds_without_human_review_claim(self):
        self.populate()
        translation = self.translation()
        translation["translation_status"] = "ai_generated_source"
        translation["reviewed_by"] = None
        translation["reviewed_at"] = None
        translation["sections"][0]["last_reviewed"] = None
        write_json(self.root / "translations/en/example-substance.json", translation)
        output = self.root / "out"
        build_catalog(self.root, output, "test", "https://example.org/releases/test")
        with sqlite3.connect(output / "opensupplementdb.sqlite") as db:
            row = db.execute("SELECT status, record_json FROM translations").fetchone()
            self.assertEqual(row[0], "ai_generated_source")
            self.assertIsNone(json.loads(row[1])["sections"][0]["last_reviewed"])
            self.assertEqual(db.execute("SELECT source_id FROM section_sources").fetchall(), [("example-study",)])

    def test_ai_generated_source_rejects_non_english_or_review_claims(self):
        self.populate()
        translation = self.translation()
        translation["translation_status"] = "ai_generated_source"
        # A section review date would incorrectly imply review.
        write_json(self.root / "translations/en/example-substance.json", translation)
        with self.assertRaises(CatalogError):
            load_catalog(self.root)
        translation["sections"][0]["last_reviewed"] = None
        translation["reviewed_by"] = "A human reviewer"
        write_json(self.root / "translations/en/example-substance.json", translation)
        with self.assertRaises(CatalogError):
            load_catalog(self.root)
        translation["reviewed_by"] = None
        translation["language"] = "de"
        write_json(self.root / "translations/de/example-substance.json", translation)
        write_json(self.root / "translations/en/example-substance.json", self.translation())
        with self.assertRaises(CatalogError):
            load_catalog(self.root)

    def test_unknown_reference_rejected(self):
        self.populate()
        translation = self.translation()
        translation["sections"][0]["text"] = "Example. {ref:missing-study}"
        write_json(self.root / "translations/en/example-substance.json", translation)
        with self.assertRaisesRegex(CatalogError, "unknown source"):
            load_catalog(self.root)

    def test_published_section_needs_reference(self):
        self.populate()
        translation = self.translation()
        translation["sections"][0]["text"] = "Unsourced finding."
        write_json(self.root / "translations/en/example-substance.json", translation)
        with self.assertRaisesRegex(CatalogError, "need a source"):
            load_catalog(self.root)

    def test_translation_references_must_match(self):
        self.populate()
        translation = self.translation("de")
        translation["sections"][0]["text"] = "Example without a citation."
        write_json(self.root / "translations/de/example-substance.json", translation)
        with self.assertRaisesRegex(CatalogError, "source references"):
            load_catalog(self.root)

    def test_stale_translation_is_excluded_from_release(self):
        self.populate()
        substance = self.substance()
        substance["content_revision"] = 2
        write_json(self.root / "data/substances/example-substance.json", substance)
        english = self.translation()
        english["based_on_content_revision"] = 2
        write_json(self.root / "translations/en/example-substance.json", english)
        translation = self.translation("de")
        write_json(self.root / "translations/de/example-substance.json", translation)
        output = self.root / "out"
        build_catalog(self.root, output, "test", "https://example.org/releases/test")
        with sqlite3.connect(output / "opensupplementdb.sqlite") as db:
            self.assertEqual(
                db.execute("SELECT language FROM translations").fetchall(), [("en",)]
            )

    def test_invalid_status_and_dates_rejected(self):
        self.populate()
        substance = self.substance()
        substance["regulatory"][0]["status"] = "definitely_natural"
        write_json(self.root / "data/substances/example-substance.json", substance)
        with self.assertRaises(CatalogError):
            load_catalog(self.root)
        substance["regulatory"][0]["status"] = "permitted"
        substance["regulatory"][0]["effective_date"] = "2026-02-31"
        write_json(self.root / "data/substances/example-substance.json", substance)
        with self.assertRaises(CatalogError):
            load_catalog(self.root)

    def test_regulatory_requires_source(self):
        self.populate()
        substance = self.substance()
        substance["regulatory"][0]["source_ids"] = []
        write_json(self.root / "data/substances/example-substance.json", substance)
        with self.assertRaises(CatalogError):
            load_catalog(self.root)

    def test_comment_must_reference_existing_section(self):
        self.populate()
        write_json(
            self.root / "data/comments/note-one.json",
            {
                "id": "note-one",
                "substance_id": "example-substance",
                "section_id": "missing",
                "kind": "research_note",
                "text": "Example note",
                "author": "Contributor",
                "created_at": "2026-01-02",
                "status": "open",
                "source_ids": [],
            },
        )
        with self.assertRaisesRegex(CatalogError, "unknown section"):
            load_catalog(self.root)


class RepositoryCatalogTest(unittest.TestCase):
    def test_live_catalog_caffeine_entry_and_train_libre_alignment(self):
        catalog = load_catalog(ROOT)
        substances = {item["id"]: item for item in catalog["substance"]}
        self.assertIn("caffeine", substances)
        caffeine = substances["caffeine"]
        self.assertEqual(caffeine["status"], "published")
        self.assertEqual(caffeine["types"], ["dietary_supplement", "drug"])
        self.assertEqual(caffeine["classification_tags"], ["stimulant"])
        self.assertEqual(
            caffeine["external_ids"]["train_libre_supplement_code"], "caffeine"
        )
        self.assertEqual(caffeine["external_ids"]["pubchem_cid"], "2519")
        self.assertEqual(caffeine["tracking"], {"enabled": True, "units": ["mg"]})
        self.assertNotIn("nutrient_mappings", caffeine)

        regulatory = {item["id"]: item for item in caffeine["regulatory"]}
        self.assertIn("wada-2026", regulatory)
        self.assertEqual(regulatory["wada-2026"]["status"], "not_listed")
        self.assertEqual(
            regulatory["wada-2026"]["source_ids"],
            ["wada-2026-prohibited-list", "wada-2026-monitoring-program"],
        )
        self.assertIn("gnbf-2026", regulatory)
        self.assertEqual(regulatory["gnbf-2026"]["status"], "not_listed")

        output = self.temp_build_dir()
        manifest = build_catalog(
            ROOT, output, "test-live", "https://example.org/releases/test-live"
        )
        self.assertEqual(manifest["substance_count"], len(substances))
        self.assertEqual(manifest["source_count"], len(catalog["source"]))

        with sqlite3.connect(output / "opensupplementdb.sqlite") as db:
            self.assertEqual(db.execute("PRAGMA integrity_check").fetchone()[0], "ok")
            self.assertEqual(db.execute("PRAGMA foreign_key_check").fetchall(), [])

            tr_row = db.execute(
                "SELECT status, record_json FROM translations WHERE substance_id = ? AND language = ?",
                ("caffeine", "en"),
            ).fetchone()
            self.assertIsNotNone(tr_row)
            self.assertEqual(tr_row[0], "ai_generated_source")
            tr_record = json.loads(tr_row[1])
            self.assertIsNone(tr_record["reviewed_by"])
            self.assertIsNone(tr_record["reviewed_at"])
            self.assertEqual(len(tr_record["sections"]), 11)
            for section in tr_record["sections"]:
                self.assertIsNone(section["last_reviewed"])

            sec_count = db.execute(
                "SELECT COUNT(*) FROM sections WHERE substance_id = ? AND language = ?",
                ("caffeine", "en"),
            ).fetchone()[0]
            self.assertEqual(sec_count, 11)

            ref_rows = db.execute(
                """
                SELECT ss.section_id, ss.source_id, s.id
                FROM section_sources ss
                LEFT JOIN sources s ON s.id = ss.source_id
                WHERE ss.substance_id = ? AND ss.language = ?
                """,
                ("caffeine", "en"),
            ).fetchall()
            self.assertGreaterEqual(len(ref_rows), 30)
            for section_id, source_id, joined_id in ref_rows:
                self.assertEqual(source_id, joined_id, f"Unresolved ref in {section_id}")

            nm_count = db.execute(
                "SELECT COUNT(*) FROM nutrient_mappings WHERE substance_id = ?",
                ("caffeine",),
            ).fetchone()[0]
            self.assertEqual(nm_count, 0)

            relations = set(
                db.execute(
                    "SELECT source_id, related_source_id FROM source_relations"
                ).fetchall()
            )
            self.assertIn(("bilondi-2024-umbrella", "bilondi-2024-corrigendum"), relations)
            self.assertIn(
                ("stein-2019-crossfit-retracted", "stein-2020-crossfit-retraction"),
                relations,
            )
            self.assertIn(
                ("ghazaleh-2024-youth-anaerobic", "ghazaleh-2024-peer-review"),
                relations,
            )

    def test_live_catalog_testosterone_and_ester_entries(self):
        esters = [
            "testosterone-enanthate",
            "testosterone-cypionate",
            "testosterone-propionate",
            "testosterone-undecanoate",
        ]
        all_ids = ["testosterone", *esters]
        catalog = load_catalog(ROOT)
        substances = {item["id"]: item for item in catalog["substance"]}
        for sid in all_ids:
            self.assertIn(sid, substances)
            record = substances[sid]
            self.assertEqual(record["status"], "published")
            self.assertEqual(record["types"], ["hormone", "drug"])
            self.assertEqual(
                record["classification_tags"],
                ["anabolic_agent", "performance_enhancing_drug", "prescription_drug"],
            )
            self.assertEqual(record["tracking"], {"enabled": True, "units": ["mg"]})
            self.assertNotIn("nutrient_mappings", record)

        self.assertEqual(substances["testosterone"]["related_ids"], esters)
        for ester in esters:
            self.assertEqual(substances[ester]["parent_id"], "testosterone")

        output = self.temp_build_dir()
        manifest = build_catalog(
            ROOT, output, "test-live", "https://example.org/releases/test-live"
        )
        self.assertEqual(manifest["substance_count"], len(substances))
        self.assertEqual(manifest["source_count"], len(catalog["source"]))

        with sqlite3.connect(output / "opensupplementdb.sqlite") as db:
            self.assertEqual(db.execute("PRAGMA integrity_check").fetchone()[0], "ok")
            self.assertEqual(db.execute("PRAGMA foreign_key_check").fetchall(), [])

            sub_rels = set(
                db.execute(
                    "SELECT substance_id, related_id, relation FROM substance_relations WHERE substance_id IN ({}) OR related_id = 'testosterone'".format(
                        ",".join("?" for _ in all_ids)
                    ),
                    all_ids,
                ).fetchall()
            )
            for ester in esters:
                self.assertIn((ester, "testosterone", "parent"), sub_rels)
                self.assertIn(("testosterone", ester, "related"), sub_rels)

            for sid in all_ids:
                tr_row = db.execute(
                    "SELECT status, record_json FROM translations WHERE substance_id = ? AND language = ?",
                    (sid, "en"),
                ).fetchone()
                self.assertIsNotNone(tr_row, sid)
                self.assertEqual(tr_row[0], "ai_generated_source")
                tr_record = json.loads(tr_row[1])
                self.assertIsNone(tr_record["reviewed_by"])
                self.assertIsNone(tr_record["reviewed_at"])
                expected_sections = 12 if sid == "testosterone" else 5
                self.assertEqual(len(tr_record["sections"]), expected_sections)
                for sec in tr_record["sections"]:
                    self.assertIsNone(sec["last_reviewed"])

                ref_rows = db.execute(
                    """
                    SELECT ss.section_id, ss.source_id, s.id
                    FROM section_sources ss
                    LEFT JOIN sources s ON s.id = ss.source_id
                    WHERE ss.substance_id = ? AND ss.language = ?
                    """,
                    (sid, "en"),
                ).fetchall()
                self.assertGreaterEqual(len(ref_rows), expected_sections)
                for section_id, source_id, joined_id in ref_rows:
                    self.assertEqual(source_id, joined_id, f"Unresolved ref in {sid}/{section_id}")

                nm_count = db.execute(
                    "SELECT COUNT(*) FROM nutrient_mappings WHERE substance_id = ?",
                    (sid,),
                ).fetchone()[0]
                self.assertEqual(nm_count, 0)

            reg_rows = {
                row[0]: (row[1], row[2])
                for row in db.execute(
                    "SELECT id, domain, status FROM regulatory_statuses WHERE substance_id = 'testosterone'"
                ).fetchall()
            }
            self.assertEqual(
                reg_rows,
                {
                    "wada-2026": ("sport", "prohibited"),
                    "wada-2027": ("sport", "prohibited"),
                    "gnbf-2026": ("sport", "prohibited"),
                    "us-dea-schedule-3": ("law", "restricted"),
                    "de-antidopg-dmmv": ("law", "restricted"),
                    "us-fda-prescription": ("medical_approval", "conditional"),
                    "eu-ema-2014-referral": ("medical_approval", "conditional"),
                },
            )

            src_rels = set(
                db.execute(
                    "SELECT source_id, related_source_id FROM source_relations"
                ).fetchall()
            )
            self.assertIn(("vigen-2013-va-cohort", "vigen-2014-correction-language"), src_rels)
            self.assertIn(("vigen-2013-va-cohort", "vigen-2014-correction-exclusions"), src_rels)
            self.assertIn(("borst-2014-route-cv", "borst-2014-peer-review"), src_rels)
            self.assertIn(("glaser-2026-pellets-retracted", "glaser-2026-pellets-retraction"), src_rels)

    def temp_build_dir(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        return Path(temp.name)


if __name__ == "__main__":
    unittest.main()
