"""§19.1 Core type contracts — TypedDict definitions with coerce helpers.

INVARIANT: field names, types, and enums here are DATA CONTRACTS (§19).
Do NOT invent new field names — append-only with coerce update.

Enum contracts:
    SlotKind      = "structured" | "unstructured" | "derived"
    SlotStatus    = "empty" | "partial" | "confirmed"
    DatumConfidence = "confirmed" | "unclear"
"""

from __future__ import annotations

from typing import Any, Literal, TypedDict

# ---------------------------------------------------------------------------
# Enum literals (§19.1)
# ---------------------------------------------------------------------------

SlotKind = Literal["structured", "unstructured", "derived"]
SlotStatus = Literal["empty", "partial", "confirmed"]
DatumConfidence = Literal["confirmed", "unclear"]
PlanConfidence = Literal["draft", "confirmed"]
SectionForm = Literal["text", "table"]
MethodKind = Literal["narrative", "compute"]

# ---------------------------------------------------------------------------
# TypedDicts (§19.1 — verbatim field contracts)
# ---------------------------------------------------------------------------


class Section(TypedDict, total=False):
    id: str                     # required
    title: str                  # required
    form: SectionForm           # "text" | "table"
    columns: list[str]          # table only
    column_roles: list[str]     # table only
    why: str
    bridge: bool
    bridge_after: str
    intro: bool


class Slot(TypedDict, total=False):
    id: str                     # required
    kind: SlotKind              # required
    name: str                   # required
    synonyms: list[str]
    unit: str | None
    period: str | None
    entity: str | None
    section_id: str
    required: bool
    source_priority: list[str]
    inputs: list[str]
    method_id: str | None
    status: SlotStatus
    min_samples: int            # default 1
    collect_tags: list[str]
    phase_id: str | None
    fixed: bool
    in_table: bool
    lexicon_ids: list[str]


class Method(TypedDict, total=False):
    id: str                     # required
    name: str
    kind: MethodKind
    rule: str
    op: str | None
    args: dict[str, Any]


class Datum(TypedDict, total=False):
    slot_id: str                # required
    value: Any                  # required
    unit: str | None
    unit_normalized: bool
    period: str | None
    entity: str | None
    text: str | None
    source_path: str
    source_tag: str | None
    anchor: str | None
    quote: str | None
    confidence: DatumConfidence
    reason: str | None
    derivation: str | None


class InsightPlan(TypedDict, total=False):
    question: str               # required
    objective: str
    entity: str | None
    foreign_entities: list[str]
    outline: list[Section]
    slots: list[Slot]
    methods: list[Method]
    confidence: PlanConfidence
    rounds: int
    replans: int
    gaps: list[str]


class FileState(TypedDict, total=False):
    path: str                   # required
    rel_path: str
    ext: str
    sha1_16: str
    tags: list[str]
    parsed_dir: str | None
    n_blocks: int
    covered_blocks: list[str]
    passes: int
    slots_hit: list[str]
    exhausted: bool
    error: str | None
    notes: list[str]


# ---------------------------------------------------------------------------
# Manifest types (§19.2)
# ---------------------------------------------------------------------------


class ManifestFile(TypedDict, total=False):
    rel_path: str               # required
    local_path: str
    tags: list[str]
    sha1_16: str
    bytes: int


class Manifest(TypedDict, total=False):
    agent_id: str               # required
    source_prefix: str
    generated_at: str
    files: list[ManifestFile]


# ---------------------------------------------------------------------------
# Scorecard types (§19.5)
# ---------------------------------------------------------------------------


class ScorecardRow(TypedDict, total=False):
    slot_id: str
    name: str
    kind: SlotKind
    required: bool
    status: SlotStatus
    n_datums: int
    min_samples: int
    sources: list[str]
    value: Any
    note: str


class ScorecardSummary(TypedDict, total=False):
    quality_pass: bool
    required_total: int
    required_confirmed: int
    required_rate: float
    anchor_rate: float
    phase_pass: bool
    consistency_pass: bool
    cell_rate: float
    period_errors: int


class Scorecard(TypedDict, total=False):
    summary: ScorecardSummary
    rows: list[ScorecardRow]
    stop_reason: str


# ---------------------------------------------------------------------------
# Coerce helpers — §19.1 contract enforcement
# "Unknown keys dropped, required keys filled with defaults."
# ---------------------------------------------------------------------------

# Default values for required fields when missing
_SECTION_DEFAULTS: dict[str, Any] = {"id": "", "title": "", "form": "text"}
_SLOT_DEFAULTS: dict[str, Any] = {
    "id": "", "kind": "unstructured", "name": "",
    "synonyms": [], "unit": None, "period": None, "entity": None,
    "section_id": "", "required": False,
    "source_priority": [], "inputs": [], "method_id": None,
    "status": "empty", "min_samples": 1,
    "collect_tags": [], "phase_id": None, "fixed": False,
    "in_table": True, "lexicon_ids": [],
}
_METHOD_DEFAULTS: dict[str, Any] = {
    "id": "", "name": "", "kind": "narrative", "rule": "", "op": None, "args": {},
}
_DATUM_DEFAULTS: dict[str, Any] = {
    "slot_id": "", "value": None, "unit": None, "unit_normalized": False,
    "period": None, "entity": None, "text": None,
    "source_path": "", "source_tag": None, "anchor": None, "quote": None,
    "confidence": "unclear", "reason": None, "derivation": None,
}
_FILESTATE_DEFAULTS: dict[str, Any] = {
    "path": "", "rel_path": "", "ext": "", "sha1_16": "",
    "tags": [], "parsed_dir": None, "n_blocks": 0,
    "covered_blocks": [], "passes": 0, "slots_hit": [],
    "exhausted": False, "error": None, "notes": [],
}
_PLAN_DEFAULTS: dict[str, Any] = {
    "question": "", "objective": "", "entity": None,
    "foreign_entities": [], "outline": [], "slots": [],
    "methods": [], "confidence": "draft",
    "rounds": 0, "replans": 0, "gaps": [],
}


def _coerce(raw: dict[str, Any], defaults: dict[str, Any]) -> dict[str, Any]:
    """Drop unknown keys, fill missing required keys with defaults.

    This is the core coerce rule from §19.1:
    'LLM/외부 dict → TypedDict 변환 시 모르는 키는 버리고
     필수 키는 기본값으로 채운다(하위 단계 KeyError 금지).'
    """
    known_keys = set(defaults.keys())
    result = {k: v for k, v in raw.items() if k in known_keys}
    for key, default in defaults.items():
        if key not in result:
            # Deep-copy mutable defaults
            if isinstance(default, (list, dict)):
                result[key] = type(default)(default)
            else:
                result[key] = default
    return result


def coerce_section(raw: dict[str, Any]) -> Section:
    """Coerce a raw dict into a Section TypedDict."""
    return _coerce(raw, _SECTION_DEFAULTS)  # type: ignore[return-value]


def coerce_slot(raw: dict[str, Any]) -> Slot:
    """Coerce a raw dict into a Slot TypedDict."""
    return _coerce(raw, _SLOT_DEFAULTS)  # type: ignore[return-value]


def coerce_method(raw: dict[str, Any]) -> Method:
    """Coerce a raw dict into a Method TypedDict."""
    return _coerce(raw, _METHOD_DEFAULTS)  # type: ignore[return-value]


def coerce_datum(raw: dict[str, Any]) -> Datum:
    """Coerce a raw dict into a Datum TypedDict."""
    return _coerce(raw, _DATUM_DEFAULTS)  # type: ignore[return-value]


def coerce_file_state(raw: dict[str, Any]) -> FileState:
    """Coerce a raw dict into a FileState TypedDict."""
    return _coerce(raw, _FILESTATE_DEFAULTS)  # type: ignore[return-value]


def coerce_plan(raw: dict[str, Any]) -> InsightPlan:
    """Coerce a raw dict into an InsightPlan TypedDict."""
    result = _coerce(raw, _PLAN_DEFAULTS)
    # Recursively coerce nested types
    if result.get("outline"):
        result["outline"] = [coerce_section(s) for s in result["outline"]]
    if result.get("slots"):
        result["slots"] = [coerce_slot(s) for s in result["slots"]]
    if result.get("methods"):
        result["methods"] = [coerce_method(m) for m in result["methods"]]
    return result  # type: ignore[return-value]
