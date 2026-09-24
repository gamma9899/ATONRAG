"""Retrieval — L2 prose search helpers.

§2.4 extract step 7: L2 보조 — L1 slot 채운 뒤 narrative slot만.
§1.4: Embedding은 L2 보조만 — structured L1은 금지.

Integrates alias_bridge + atomic_store + IndexDB for unified search.
"""

from __future__ import annotations

import logging
from typing import Any

from doc_insight_agent.alias_bridge import bridge_query
from doc_insight_agent.atomic_store import AtomicProseStore
from doc_insight_agent.schema import Datum, Slot, coerce_datum

logger = logging.getLogger(__name__)


def search_prose_hits(
    query: str,
    *,
    index_db: Any = None,
    limit: int = 5,
    source_tags: list[str] | None = None,
) -> list[dict[str, Any]]:
    """Search prose index for narrative hits.

    §2.4 extract step 7: Used AFTER L1 structured slots are filled.
    Only for L2 narrative/unstructured slot filling.

    Expands query via alias bridge for broader matching.
    """
    if index_db is None:
        return []

    # Expand query via alias bridge
    expanded_tokens = bridge_query(query, index_db)
    expanded_query = " ".join(expanded_tokens)

    # Search via atomic store
    store = AtomicProseStore(index_db)
    results = store.query(
        expanded_query, limit=limit, source_tags=source_tags,
    )

    return results


def fill_narrative_slots(
    slots: list[Slot],
    accepted: dict[str, list[Datum]],
    *,
    query: str = "",
    index_db: Any = None,
    limit_per_slot: int = 3,
) -> dict[str, list[Datum]]:
    """Fill unstructured/narrative slots from prose retrieval.

    Only fills slots that are:
    - kind == 'unstructured'
    - not yet confirmed
    - not already filled by extract

    Returns new datums to merge into accepted.
    """
    if index_db is None:
        return {}

    new_datums: dict[str, list[Datum]] = {}

    for slot in slots:
        if slot.get("kind") != "unstructured":
            continue

        slot_id = slot["id"]

        # Skip already confirmed
        existing = accepted.get(slot_id, [])
        if existing and any(d.get("confidence") == "confirmed" for d in existing):
            continue

        # Build search query from slot name + synonyms + original query
        slot_name = slot.get("name", "")
        synonyms = slot.get("synonyms", [])
        search_terms = [slot_name] + synonyms
        if query:
            search_terms.append(query)
        search_query = " ".join(t for t in search_terms if t)

        # Get collect_tags filter
        collect_tags = slot.get("collect_tags") or None

        # Search
        hits = search_prose_hits(
            search_query,
            index_db=index_db,
            limit=limit_per_slot,
            source_tags=collect_tags,
        )

        for hit in hits:
            d = coerce_datum({
                "slot_id": slot_id,
                "value": None,
                "text": hit.get("text", "")[:500],
                "source_path": hit.get("source_path", ""),
                "source_tag": hit.get("source_tag", ""),
                "anchor": hit.get("anchor", ""),
                "confidence": "unclear",  # L2 hits are lower confidence
                "reason": "l2_prose_retrieval",
            })
            new_datums.setdefault(slot_id, []).append(d)

    return new_datums
