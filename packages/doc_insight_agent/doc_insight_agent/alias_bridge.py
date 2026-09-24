"""Alias bridge — L1↔L2 term alias synchronization.

§2.4 plan step 3: sync_lexicon_aliases → index DB (alias_bridge).
Bridges structured slot names (L1) to prose search terms (L2).
"""

from __future__ import annotations

import logging
from typing import Any

logger = logging.getLogger(__name__)


def sync_lexicon_aliases(
    lexicon: dict[str, Any],
    index_db: Any,
) -> int:
    """Sync lexicon surface forms to index as aliases.

    For each slot_hint in the lexicon, creates bidirectional alias mappings
    so that L2 prose search can find content related to L1 structured slots.

    Args:
        lexicon: from build_lexicon() — has surfaces and slot_hints.
        index_db: IndexDB instance.

    Returns:
        Number of aliases synced.
    """
    if index_db is None:
        return 0

    surfaces = lexicon.get("surfaces", {})
    slot_hints = lexicon.get("slot_hints", {})
    count = 0

    # Sync surface forms: canonical → aliases
    mappings: list[tuple[str, str, str]] = []
    for canonical, forms in surfaces.items():
        for form in forms:
            if form.lower() != canonical:
                mappings.append((canonical, form.lower(), "lexicon"))
        # Self-mapping for completeness
        mappings.append((canonical, canonical, "lexicon"))

    # Sync slot_hints: slot_id → surface keys
    for slot_id, surface_keys in slot_hints.items():
        for key in surface_keys:
            mappings.append((slot_id, key, "slot_hint"))
            # Also map canonical surfaces as aliases for the slot
            for form in surfaces.get(key, []):
                mappings.append((slot_id, form.lower(), "slot_hint"))

    if mappings:
        index_db.add_aliases_batch(mappings)
        count = len(mappings)

    logger.debug("Synced %d lexicon aliases to index", count)
    return count


def resolve_alias(term: str, index_db: Any = None) -> list[str]:
    """Resolve a term to all its canonical forms via index.

    Returns the input term plus any canonical mappings found.
    """
    result = [term]
    if index_db is None:
        return result

    canonicals = index_db.resolve_alias(term)
    for c in canonicals:
        if c not in result:
            result.append(c)

    return result


def expand_aliases(term: str, index_db: Any = None) -> list[str]:
    """Expand a canonical term to all its aliases.

    Useful for broadening search queries.
    """
    result = [term]
    if index_db is None:
        return result

    aliases = index_db.expand_term(term)
    for a in aliases:
        if a not in result:
            result.append(a)

    return result


def bridge_query(
    query: str,
    index_db: Any = None,
) -> list[str]:
    """Expand a query string using alias bridge.

    Tokenizes the query, resolves each token's aliases,
    returns expanded token list for broader L2 search.
    """
    import re
    tokens = re.findall(r"[a-z0-9\uac00-\ud7af]+", query.lower())

    expanded: list[str] = []
    for token in tokens:
        expanded.append(token)
        if index_db:
            for alias in index_db.expand_term(token):
                if alias not in expanded:
                    expanded.append(alias)
            for canonical in index_db.resolve_alias(token):
                if canonical not in expanded:
                    expanded.append(canonical)

    return expanded
