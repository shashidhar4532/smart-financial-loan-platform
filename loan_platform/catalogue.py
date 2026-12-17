"""Evidence-preserving catalogue for legacy personal loans and reviewed category records."""
import json
from pathlib import Path
from pydantic import BaseModel, ConfigDict, Field
from typing import Literal

ROOT = Path(__file__).resolve().parents[1]
CATEGORIES = ("personal", "home", "education", "vehicle", "gold")
RAW_NAMES = {"axis_bank": "axis", "bank_of_baroda": "bankofbaroda", "canara_bank": "canara",
             "icici_bank": "icici", "kotak_mahindra_bank": "kotak"}


class PublishedRule(BaseModel):
    model_config = ConfigDict(extra="forbid", allow_inf_nan=False)
    field: str
    operator: Literal["min", "max", "equals", "confirmation", "in", "max_at_maturity"]
    value: float | bool | str | list[str] | None = None
    source_index: int = Field(ge=0)
    evidence: str = Field(min_length=1, max_length=800)
    label: str
    employment_types: list[str] | None = None
    exhaustive: bool = False


class CategoryRecord(BaseModel):
    model_config = ConfigDict(extra="forbid")
    schema_version: Literal["category-v1"]
    id: str = Field(pattern=r"^[a-z0-9_]+$")
    category: Literal["personal", "home", "education", "vehicle", "gold"]
    lender: str
    product_name: str
    repayment_type: Literal["emi", "deferred_emi", "bullet", "overdraft", "unknown"]
    sources: list[dict] = Field(min_length=1)
    product: dict
    rules: list[PublishedRule] = Field(min_length=1)
    notes: list[str]
    documents: dict = Field(default_factory=dict)


def recover_sources(raw, product_id):
    sources = raw.get("sources") or [raw.get("source", {})]
    if any(s.get("url") for s in sources):
        return sources
    name = RAW_NAMES.get(product_id)
    if not name:
        return sources
    path = ROOT / "data" / "processed" / "other_banks" / f"{name}_personal_loan_v1.json"
    if not path.exists():
        return sources
    original = json.loads(path.read_text(encoding="utf-8"))
    pages = original.get("pages", [])
    if isinstance(pages, dict):
        pages = list(pages.values())
    result = []
    for page in pages:
        nested = page.get("source") or {}
        if page.get("url") or nested.get("url"):
            result.append({"url": page.get("url") or nested.get("url"),
                           "retrieved_at_utc": page.get("retrieved_at_utc") or nested.get("retrieved_at_utc"),
                           "page": page.get("page_name") or page.get("page_key"),
                           "verification_status": "historical_scraped_source",
                           "source_file": str(path.relative_to(ROOT)).replace('\\', '/')})
    return result


def category_records():
    records = []
    for file in sorted((ROOT / "data" / "catalogue").glob("*.json")):
        record = CategoryRecord.model_validate_json(file.read_text(encoding="utf-8"))
        if any(rule.source_index >= len(record.sources) for rule in record.rules):
            raise ValueError(f"Invalid source reference in {file.name}")
        if any(not str(s.get("url", "")).startswith("https://") or not s.get("retrieved_at_utc") for s in record.sources):
            raise ValueError(f"Missing source provenance in {file.name}")
        records.append(record.model_dump())
    return records


def coverage(records):
    lenders = sorted({p["lender"] for p in records})
    return [{"id": category, "available": any(p["category"] == category and p["evaluation_available"] for p in records),
             "product_count": sum(p["category"] == category for p in records),
             "evaluation_count": sum(p["category"] == category and p["evaluation_available"] for p in records),
             "lenders": [lender for lender in lenders if any(p["category"] == category and p["lender"] == lender for p in records)]}
            for category in CATEGORIES]
