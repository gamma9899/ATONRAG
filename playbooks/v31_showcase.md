# ATON-RAG v3.1 Showcase Playbook

This synthetic tenant demonstrates:
- Non-numeric qualitative policy documents mapped to `clause` nodes (`defines_rule`, `has_exception`, `applies_to`)
- Multi-table deterministic auto-join (`plant_production ⋈ plant_capacity` on `plant`)
- Enterprise ACL (`finance_exec`) and Korean PII masking on restricted board memos
