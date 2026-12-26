"""Enterprise Security, ACL Auth Resolution, PII Masking & LLM Cost Telemetry (P4-W6).

INVARIANT: Zero tenant-specific strings anywhere in this module.
"""

from __future__ import annotations

import base64
import json
import re
from typing import Any

# Default conservative per-1M-token pricing table (USD)
_DEFAULT_MODEL_PRICING: dict[str, tuple[float, float]] = {
    "gpt-4o": (2.50, 10.00),
    "gpt-4o-mini": (0.15, 0.60),
    "gpt-4.1": (2.00, 8.00),
    "gpt-4.1-mini": (0.40, 1.60),
    "claude-3-5-sonnet": (3.00, 15.00),
    "gemini-2.5-pro": (1.25, 10.00),
    "gemini-2.5-flash": (0.30, 2.50),
}

_PII_PATTERNS: list[tuple[str, re.Pattern[str], str]] = [
    ("kr_rrn", re.compile(r"\b\d{6}-[1-4]\d{6}\b"), "[REDACTED_RRN]"),
    ("phone", re.compile(r"\b01[016789]-\d{3,4}-\d{4}\b"), "[REDACTED_PHONE]"),
    ("card", re.compile(r"\b(?:\d{4}[-\s]?){3}\d{4}\b"), "[REDACTED_CARD]"),
    ("email", re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"), "[REDACTED_EMAIL]"),
]


def _decode_jwt_payload(token: str) -> dict[str, Any]:
    parts = token.split(".")
    if len(parts) < 2:
        return {}
    seg = parts[1]
    pad = "=" * ((4 - len(seg) % 4) % 4)
    try:
        raw = base64.urlsafe_b64decode((seg + pad).encode("ascii"))
        data = json.loads(raw.decode("utf-8"))
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def resolve_auth_context(
    authorization: str | None,
    fallback_groups: list[str] | None = None,
) -> dict[str, Any]:
    """Extract caller identity and ACL groups from Authorization Bearer header.

    Supported formats:
      - `Bearer group:finance,exec` (lightweight gateway / dev format)
      - `Bearer <header>.<payload>.<sig>` (JWT payload `groups` / `roles` / `sub`)
    NOTE: Signature verification should be terminated at the upstream API gateway / IdP.
    """
    auth = str(authorization or "").strip()
    if auth.lower().startswith("bearer "):
        token = auth[7:].strip()
        if token.lower().startswith("group:"):
            groups = [g.strip() for g in token[6:].split(",") if g.strip()]
            return {
                "authenticated": True,
                "auth_scheme": "bearer_group",
                "subject": "bearer_caller",
                "user_groups": groups or (list(fallback_groups) if fallback_groups is not None else []),
            }
        if token.count(".") >= 2:
            payload = _decode_jwt_payload(token)
            if payload:
                raw_groups = payload.get("groups") or payload.get("roles") or []
                if isinstance(raw_groups, str):
                    groups = [g.strip() for g in raw_groups.split(",") if g.strip()]
                elif isinstance(raw_groups, list):
                    groups = [str(g).strip() for g in raw_groups if str(g).strip()]
                else:
                    groups = []
                return {
                    "authenticated": True,
                    "auth_scheme": "jwt",
                    "subject": str(payload.get("sub") or payload.get("email") or "jwt_user"),
                    "user_groups": groups if groups else (list(fallback_groups) if fallback_groups is not None else []),
                }

    return {
        "authenticated": False,
        "auth_scheme": "none",
        "subject": "anonymous",
        "user_groups": list(fallback_groups) if fallback_groups is not None else None,
    }


def mask_pii(text: str) -> tuple[str, list[str]]:
    """Mask Korean RRN, mobile phone numbers, email addresses, and 16-digit card numbers."""
    if not text:
        return "", []
    masked = str(text)
    found: list[str] = []
    for label, pattern, replacement in _PII_PATTERNS:
        matches = pattern.findall(masked)
        if matches:
            found.extend([label] * len(matches))
            masked = pattern.sub(replacement, masked)
    return masked, found


def estimate_llm_cost(
    prompt_tokens: int,
    completion_tokens: int,
    model: str = "",
) -> float:
    """Estimate USD cost for token counts based on conservative per-1M pricing."""
    pt = max(0, int(prompt_tokens or 0))
    ct = max(0, int(completion_tokens or 0))
    if pt == 0 and ct == 0:
        return 0.0
    m_low = str(model or "").strip().lower()
    in_price, out_price = (0.50, 1.50)
    for key, prices in _DEFAULT_MODEL_PRICING.items():
        if key in m_low:
            in_price, out_price = prices
            break
    cost = (pt / 1_000_000.0) * in_price + (ct / 1_000_000.0) * out_price
    return round(cost, 6)
