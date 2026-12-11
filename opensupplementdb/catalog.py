"""Load catalog sources and enforce cross-file invariants."""

from collections import Counter
from datetime import date
import json
from pathlib import Path
import re

from jsonschema import Draft202012Validator, FormatChecker
from referencing import Registry, Resource

REFERENCE = re.compile(r"\{ref:([a-z0-9]+(?:-[a-z0-9]+)*)\}")
LOCALE = re.compile(r"^[a-z]{2,3}(?:-[A-Z]{2})?$")
KINDS = ("substance", "source", "comment", "translation")


class CatalogError(ValueError):
    """The catalog cannot be safely published."""


def _read_json(path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise CatalogError(f"{path}: {exc}") from exc


def load_catalog(root):
    root = Path(root)
    schemas = {
        kind: _read_json(root / "schema" / f"{kind}.schema.json") for kind in KINDS
    }
    common = _read_json(root / "schema" / "common.schema.json")
    registry = Registry().with_resource(
        "common.schema.json", Resource.from_contents(common)
    )
    validators = {
        kind: Draft202012Validator(
            schema, registry=registry, format_checker=FormatChecker()
        )
        for kind, schema in schemas.items()
    }
    paths = {
        "substance": (root / "data" / "substances").glob("*.json"),
        "source": (root / "data" / "sources").glob("*.json"),
        "comment": (root / "data" / "comments").glob("*.json"),
        "translation": (root / "translations").glob("*/*.json"),
    }
    items = {kind: [] for kind in KINDS}
    for kind in KINDS:
        for path in sorted(paths[kind]):
            record = _read_json(path)
            errors = sorted(
                validators[kind].iter_errors(record), key=lambda e: str(list(e.path))
            )
            if errors:
                raise CatalogError(
                    f"{path}: {errors[0].message} at {'/'.join(map(str, errors[0].path))}"
                )
            identifier = (
                record["substance_id"] if kind == "translation" else record["id"]
            )
            if path.stem != identifier:
                raise CatalogError(f"{path}: filename must match {identifier}")
            if kind == "translation" and (
                not LOCALE.fullmatch(path.parent.name)
                or path.parent.name != record["language"]
            ):
                raise CatalogError(f"{path}: language must match its directory")
            items[kind].append(record)
    validate_links(items)
    return items


def _unique(records, key, label):
    result = {}
    for record in records:
        identity = key(record)
        if identity in result:
            raise CatalogError(f"duplicate {label}: {identity}")
        result[identity] = record
    return result


def validate_links(items):
    substances = _unique(items["substance"], lambda x: x["id"], "substance")
    sources = _unique(items["source"], lambda x: x["id"], "source")
    _unique(items["comment"], lambda x: x["id"], "comment")
    translations = _unique(
        items["translation"],
        lambda x: (x["substance_id"], x["language"]),
        "translation",
    )
    legacy_ids = set()
    for substance in substances.values():
        for legacy_id in substance.get("legacy_ids", []):
            if legacy_id in substances or legacy_id in legacy_ids:
                raise CatalogError(
                    f"{substance['id']}: conflicting legacy ID {legacy_id}"
                )
            legacy_ids.add(legacy_id)

    def check_sources(ids, context):
        for source_id in ids:
            if source_id not in sources:
                raise CatalogError(f"{context}: unknown source {source_id}")

    for source in sources.values():
        check_sources(source.get("related_source_ids", []), source["id"])
    for substance in substances.values():
        identifier = substance["id"]
        for related in [substance.get("parent_id"), *substance.get("related_ids", [])]:
            if related is not None and (
                related not in substances or related == identifier
            ):
                raise CatalogError(f"{identifier}: invalid related substance {related}")
        if date.fromisoformat(substance["updated_at"]) < date.fromisoformat(
            substance["created_at"]
        ):
            raise CatalogError(f"{identifier}: updated_at precedes created_at")
        if substance["tracking"]["enabled"] and not substance["tracking"]["units"]:
            raise CatalogError(f"{identifier}: tracking requires at least one unit")
        _unique(
            substance["regulatory"],
            lambda x: x["id"],
            f"regulatory status in {identifier}",
        )
        for status in substance["regulatory"]:
            check_sources(status["source_ids"], f"{identifier}/{status['id']}")
            if (
                status.get("expires_at")
                and status["expires_at"] < status["effective_date"]
            ):
                raise CatalogError(
                    f"{identifier}/{status['id']}: expiry precedes effective date"
                )
        _unique(substance.get("recommendations", []), lambda x: x["id"],
                f"recommendation in {identifier}")
        for recommendation in substance.get("recommendations", []):
            check_sources(recommendation["source_ids"], f"{identifier}/{recommendation['id']}")
            if (recommendation["clinical_review"]["status"] == "approved"
                    and recommendation["legal_review"]["status"] == "approved"
                    and not recommendation["jurisdictions"]):
                raise CatalogError(f"{identifier}/{recommendation['id']}: approved recommendation requires jurisdictions")
            schedule = recommendation.get("schedule")
            if schedule and schedule["kind"] == "interval" and schedule.get("interval_days", 0) < 2:
                raise CatalogError(
                    f"{identifier}/{recommendation['id']}: interval schedule requires interval_days >= 2"
                )
            applicability = recommendation.get("applicability")
            if applicability:
                min_w = applicability.get("min_weight_kg")
                max_w = applicability.get("max_weight_kg")
                if min_w is not None and max_w is not None and min_w > max_w:
                    raise CatalogError(
                        f"{identifier}/{recommendation['id']}: min_weight_kg exceeds max_weight_kg"
                    )
        for mapping in substance.get("nutrient_mappings", []):
            check_sources(mapping["source_ids"], f"{identifier}/nutrient mapping")
        english = translations.get((identifier, "en"))
        if substance["status"] == "published" and (
            not english
            or not english["sections"]
            or english["based_on_content_revision"] != substance["content_revision"]
            or english["translation_status"] in {"draft", "outdated"}
        ):
            raise CatalogError(
                f"{identifier}: published substances need current English sections"
            )

    for translation in translations.values():
        identifier = translation["substance_id"]
        if identifier not in substances:
            raise CatalogError(f"translation for unknown substance {identifier}")
        if (
            translation["based_on_content_revision"]
            > substances[identifier]["content_revision"]
        ):
            raise CatalogError(
                f"{identifier}/{translation['language']}: translation refers to a future revision"
            )
        sections = _unique(
            translation["sections"],
            lambda x: x["id"],
            f"section in {identifier}/{translation['language']}",
        )
        for section in sections.values():
            references = REFERENCE.findall(section["text"])
            if "{ref:" in REFERENCE.sub("", section["text"]):
                raise CatalogError(f"{identifier}/{section['id']}: malformed reference")
            check_sources(references, f"{identifier}/{section['id']}")
            if (
                substances[identifier]["status"] == "published"
                and translation["language"] == "en"
                and not references
            ):
                raise CatalogError(
                    f"{identifier}/{section['id']}: published English sections need a source"
                )
        if translation["language"] != "en" and translation[
            "translation_status"
        ] not in {"draft", "outdated"}:
            english = translations.get((identifier, "en"))
            if not english:
                raise CatalogError(
                    f"{identifier}/{translation['language']}: English translation is missing"
                )
            if (
                translation["based_on_content_revision"]
                != substances[identifier]["content_revision"]
            ):
                continue  # The build treats older translations as outdated.
            english_sections = {x["id"]: x for x in english["sections"]}
            if set(sections) != set(english_sections):
                raise CatalogError(
                    f"{identifier}/{translation['language']}: sections differ from English"
                )
            for section_id, section in sections.items():
                original = english_sections[section_id]
                if section["kind"] != original["kind"] or Counter(
                    REFERENCE.findall(section["text"])
                ) != Counter(REFERENCE.findall(original["text"])):
                    raise CatalogError(
                        f"{identifier}/{translation['language']}/{section_id}: source references or kind differ from English"
                    )

    for comment in items["comment"]:
        identifier = comment["substance_id"]
        if identifier not in substances:
            raise CatalogError(f"{comment['id']}: unknown substance {identifier}")
        check_sources(comment["source_ids"], comment["id"])
        section_id = comment.get("section_id")
        if section_id:
            english = translations.get((identifier, "en"), {})
            if section_id not in {x["id"] for x in english.get("sections", [])}:
                raise CatalogError(f"{comment['id']}: unknown section {section_id}")
