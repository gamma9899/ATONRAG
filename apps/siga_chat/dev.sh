#!/usr/bin/env bash
# SIGA-RAG siga_chat local development runner (§18.2 Row E)

set -e

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
export PYTHONPATH="${REPO_ROOT}:${REPO_ROOT}/packages/doc_insight_agent:${REPO_ROOT}/packages/doc_normalize_tool:${REPO_ROOT}/packages/doc_read_tool:${REPO_ROOT}/packages/doc_index_tool:${REPO_ROOT}/packages/parse_harness:${REPO_ROOT}/packages/shared_doc_kit:${PYTHONPATH}"

export BE_PORT="${BE_PORT:-8000}"
export HOST="${HOST:-0.0.0.0}"

# Production lookup profile defaults (§6.2)
export DIA_LOOKUP="${DIA_LOOKUP:-1}"
export DIA_NOTES="${DIA_NOTES:-1}"
export DIA_NORMALIZE_LIVE="${DIA_NORMALIZE_LIVE:-0}"

echo "Starting SIGA-RAG Chat Server on http://${HOST}:${BE_PORT}..."
exec uv run python -m uvicorn apps.siga_chat.backend.server:app --host "${HOST}" --port "${BE_PORT}"
