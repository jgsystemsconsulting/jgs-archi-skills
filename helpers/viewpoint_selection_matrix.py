#!/usr/bin/env python3
# Copyright (c) 2026 JG Systems Consulting Ltd. Source: https://github.com/jgsystemsconsulting/jgs-archi-skills. See LICENSE.
# SPDX-License-Identifier: MPL-2.0
"""Rank ArchiMate viewpoint *keys* from intent axes. Stdlib only.

Candidates are fixture keys + axis tags only. Full viewpoint definitions stay on
MCP resources (archimate://recipes/*, archimate://reference/archimate-view-patterns).
Do not embed element-type or relationship catalogs here.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

# Axis-tagged keys only — no metamodel tables.
CANDIDATES: list[dict[str, Any]] = [
    {
        "key": "organization",
        "archi_id": "organization",
        "label": "Organization",
        "purposes": {"design", "inform"},
        "abstractions": {"detail", "coherence"},
        "concern_tags": {"organization", "actors", "roles", "departments", "responsibilities"},
        "stakeholder_tags": {"business-owner", "hr", "process-owner", "architect"},
    },
    {
        "key": "business-process",
        "archi_id": "business_process_cooperation",
        "label": "Business Process Cooperation",
        "purposes": {"design", "inform"},
        "abstractions": {"detail", "coherence"},
        "concern_tags": {"process", "workflow", "service", "roles", "operations", "cooperation"},
        "stakeholder_tags": {"business-analyst", "process-owner", "operations"},
    },
    {
        "key": "business-product",
        "archi_id": "product",
        "label": "Product",
        "purposes": {"inform", "decide"},
        "abstractions": {"overview", "coherence"},
        "concern_tags": {"product", "value", "offering", "customer", "contracts"},
        "stakeholder_tags": {"product-owner", "executive", "sales"},
    },
    {
        "key": "application-cooperation",
        "archi_id": "application_cooperation",
        "label": "Application Cooperation",
        "purposes": {"design", "decide"},
        "abstractions": {"overview", "coherence"},
        "concern_tags": {"integration", "cooperation", "interfaces", "data-exchange"},
        "stakeholder_tags": {"integration-architect", "architect", "developer"},
    },
    {
        "key": "application-structure",
        "archi_id": "application_structure",
        "label": "Application Structure",
        "purposes": {"design", "inform"},
        "abstractions": {"detail", "coherence"},
        "concern_tags": {"applications", "components", "interfaces", "structure", "systems"},
        "stakeholder_tags": {"application-architect", "developer", "architect"},
    },
    {
        "key": "application-usage",
        "archi_id": "application_usage",
        "label": "Application Usage",
        "purposes": {"inform", "design"},
        "abstractions": {"coherence", "detail"},
        "concern_tags": {"usage", "support", "business-support", "services"},
        "stakeholder_tags": {"business-analyst", "application-architect"},
    },
    {
        "key": "implementation-deployment",
        "archi_id": "implementation_deployment",
        "label": "Implementation and Deployment",
        "purposes": {"design", "inform"},
        "abstractions": {"detail", "coherence"},
        "concern_tags": {"deployment", "artifacts", "hosting", "environments", "runtime"},
        "stakeholder_tags": {"application-architect", "technology-architect", "ops", "developer"},
    },
    {
        "key": "technology",
        "archi_id": "technology",
        "label": "Technology",
        "purposes": {"design", "inform"},
        "abstractions": {"detail", "coherence"},
        "concern_tags": {"infrastructure", "nodes", "networks", "technology", "platform"},
        "stakeholder_tags": {"infrastructure", "ops", "technology-architect"},
    },
    {
        "key": "technology-usage",
        "archi_id": "technology_usage",
        "label": "Technology Usage",
        "purposes": {"inform", "design"},
        "abstractions": {"coherence", "detail"},
        "concern_tags": {"hosting", "infrastructure-support", "platform", "utilization"},
        "stakeholder_tags": {"technology-architect", "application-architect", "ops"},
    },
    {
        "key": "information-structure",
        "archi_id": "information_structure",
        "label": "Information Structure",
        "purposes": {"design", "inform"},
        "abstractions": {"detail", "coherence"},
        "concern_tags": {"information", "data-model", "entities", "domain-data", "meaning"},
        "stakeholder_tags": {"data-architect", "business-analyst", "architect"},
    },
    {
        "key": "service-realization",
        "archi_id": "service_realization",
        "label": "Service Realization",
        "purposes": {"design", "inform"},
        "abstractions": {"coherence", "detail"},
        "concern_tags": {"service-delivery", "realization", "behaviour", "processes"},
        "stakeholder_tags": {"business-analyst", "application-architect", "process-owner"},
    },
    {
        "key": "physical",
        "archi_id": "physical",
        "label": "Physical",
        "purposes": {"design", "inform"},
        "abstractions": {"detail", "coherence"},
        "concern_tags": {"facilities", "equipment", "locations", "physical"},
        "stakeholder_tags": {"facilities", "ops", "technology-architect"},
    },
    {
        "key": "stakeholder",
        "archi_id": "stakeholder",
        "label": "Stakeholder",
        "purposes": {"inform", "decide"},
        "abstractions": {"overview", "coherence"},
        "concern_tags": {"stakeholders", "drivers", "assessments", "concerns", "buy-in"},
        "stakeholder_tags": {"executive", "sponsor", "architect", "business-owner"},
    },
    {
        "key": "goal-realization",
        "archi_id": "goal_realization",
        "label": "Goal Realization",
        "purposes": {"decide", "design"},
        "abstractions": {"coherence", "detail"},
        "concern_tags": {"goals", "outcomes", "principles", "requirements", "traceability"},
        "stakeholder_tags": {"sponsor", "architect", "business-analyst"},
    },
    {
        "key": "requirements-realization",
        "archi_id": "requirements_realization",
        "label": "Requirements Realization",
        "purposes": {"design", "decide"},
        "abstractions": {"detail", "coherence"},
        "concern_tags": {"requirements", "constraints", "realization", "compliance", "verification"},
        "stakeholder_tags": {"business-analyst", "architect", "developer"},
    },
    {
        "key": "motivation",
        "archi_id": "motivation",
        "label": "Motivation",
        "purposes": {"design", "decide", "inform"},
        "abstractions": {"overview", "coherence"},
        "concern_tags": {"goals", "drivers", "principles", "requirements", "outcomes", "why"},
        "stakeholder_tags": {"executive", "sponsor", "architect", "business-owner"},
    },
    {
        "key": "strategy",
        "archi_id": "strategy",
        "label": "Strategy",
        "purposes": {"decide", "inform"},
        "abstractions": {"overview", "coherence"},
        "concern_tags": {"strategy", "courses-of-action", "resources", "outcomes", "direction"},
        "stakeholder_tags": {"executive", "strategy", "sponsor", "enterprise-architect"},
    },
    {
        "key": "capability-map",
        "archi_id": "capability",
        "label": "Capability Map",
        "purposes": {"decide", "inform"},
        "abstractions": {"overview", "coherence"},
        "concern_tags": {"capabilities", "strategy", "heat-map", "investment"},
        "stakeholder_tags": {"executive", "strategy", "enterprise-architect", "sponsor"},
    },
    {
        "key": "value-stream",
        "archi_id": "value_stream",
        "label": "Value Stream",
        "purposes": {"inform", "decide", "design"},
        "abstractions": {"overview", "coherence"},
        "concern_tags": {"value-stream", "stages", "value", "customer-journey", "capabilities"},
        "stakeholder_tags": {"executive", "strategy", "product-owner", "business-owner"},
    },
    {
        "key": "outcome-realization",
        "archi_id": "outcome_realization",
        "label": "Outcome Realization",
        "purposes": {"decide", "inform"},
        "abstractions": {"coherence", "overview"},
        "concern_tags": {"outcomes", "value", "capability-impact", "benefits"},
        "stakeholder_tags": {"executive", "sponsor", "strategy", "enterprise-architect"},
    },
    {
        "key": "resource-map",
        "archi_id": "resource",
        "label": "Resource Map",
        "purposes": {"decide", "inform"},
        "abstractions": {"overview", "coherence"},
        "concern_tags": {"resources", "assets", "funding", "staffing", "capabilities"},
        "stakeholder_tags": {"executive", "strategy", "finance", "enterprise-architect"},
    },
    {
        "key": "project",
        "archi_id": "project",
        "label": "Project",
        "purposes": {"decide", "inform"},
        "abstractions": {"detail", "coherence"},
        "concern_tags": {"projects", "delivery", "work-packages", "timeline"},
        "stakeholder_tags": {"program-manager", "project-manager", "sponsor"},
    },
    {
        "key": "migration",
        "archi_id": "migration",
        "label": "Migration",
        "purposes": {"decide", "design"},
        "abstractions": {"overview", "coherence"},
        "concern_tags": {"plateaus", "gaps", "transitions", "target-state", "migration"},
        "stakeholder_tags": {"program-manager", "enterprise-architect", "sponsor"},
    },
    {
        "key": "implementation-migration",
        "archi_id": "implementation_migration",
        "label": "Implementation and Migration",
        "purposes": {"decide", "design"},
        "abstractions": {"overview", "coherence"},
        "concern_tags": {"roadmap", "migration", "work-packages", "plateaus", "transition"},
        "stakeholder_tags": {"program-manager", "architect", "sponsor"},
    },
    {
        "key": "layered",
        "archi_id": "layered",
        "label": "Layered",
        "purposes": {"inform", "decide"},
        "abstractions": {"overview", "coherence"},
        "concern_tags": {"landscape", "cross-layer", "alignment", "overview"},
        "stakeholder_tags": {"architect", "executive", "enterprise-architect"},
    },
]

DEFAULT_THRESHOLD = 3
PURPOSE_ALIASES = {
    "design": "design",
    "decide": "decide",
    "decision": "decide",
    "inform": "inform",
    "communicate": "inform",
    "explain": "inform",
}
ABSTRACTION_ALIASES = {
    "overview": "overview",
    "high": "overview",
    "high-level": "overview",
    "coherence": "coherence",
    "mixed": "coherence",
    "both": "coherence",
    "detail": "detail",
    "detailed": "detail",
    "details": "detail",
    "low": "detail",
}


def _tokens(values: list[str] | None) -> set[str]:
    out: set[str] = set()
    for v in values or []:
        for part in str(v).casefold().replace("_", "-").replace("/", " ").split():
            part = part.strip("-")
            if part:
                out.add(part)
                out.add(part.replace("-", ""))
    return out


def normalize_intent(data: dict[str, Any]) -> dict[str, Any]:
    if not isinstance(data, dict):
        raise ValueError("intent must be a JSON object")
    missing = [k for k in ("stakeholders", "concerns", "purpose", "abstraction") if k not in data]
    if missing:
        raise ValueError(f"missing required fields: {', '.join(missing)}")
    if not isinstance(data["stakeholders"], list) or not isinstance(data["concerns"], list):
        raise ValueError("stakeholders and concerns must be arrays")
    purpose_raw = str(data["purpose"]).casefold().strip()
    abs_raw = str(data["abstraction"]).casefold().strip()
    purpose = PURPOSE_ALIASES.get(purpose_raw, purpose_raw)
    abstraction = ABSTRACTION_ALIASES.get(abs_raw, abs_raw)
    if purpose not in {"design", "decide", "inform"}:
        purpose = purpose_raw
    if abstraction not in {"overview", "coherence", "detail"}:
        abstraction = abs_raw
    return {
        "stakeholders": [str(s) for s in data["stakeholders"]],
        "concerns": [str(c) for c in data["concerns"]],
        "purpose": purpose,
        "abstraction": abstraction,
    }


def score_candidate(cand: dict[str, Any], intent: dict[str, Any]) -> tuple[int, list[str]]:
    score = 0
    matched: list[str] = []
    purpose = intent["purpose"]
    abstraction = intent["abstraction"]
    if purpose in cand["purposes"]:
        score += 2
        matched.append(f"purpose:{purpose}")
    if abstraction in cand["abstractions"]:
        score += 2
        matched.append(f"abstraction:{abstraction}")
    st_tokens = _tokens(intent["stakeholders"])
    co_tokens = _tokens(intent["concerns"])
    for tag in cand["stakeholder_tags"]:
        tset = _tokens([tag])
        if st_tokens & tset:
            score += 1
            matched.append(f"stakeholder:{tag}")
    for tag in cand["concern_tags"]:
        tset = _tokens([tag])
        if co_tokens & tset:
            score += 1
            matched.append(f"concern:{tag}")
    return score, matched


def rank(intent: dict[str, Any], threshold: int = DEFAULT_THRESHOLD) -> dict[str, Any]:
    norm = normalize_intent(intent)
    ranked = []
    for cand in CANDIDATES:
        sc, matched = score_candidate(cand, norm)
        ranked.append(
            {
                "key": cand["key"],
                "archi_id": cand["archi_id"],
                "label": cand["label"],
                "score": sc,
                "matched": matched,
            }
        )
    ranked.sort(key=lambda r: (-r["score"], r["key"]))
    top = ranked[0]["score"] if ranked else 0
    return {
        "ranked": ranked,
        "threshold": threshold,
        "standard_fit": top >= threshold,
        "intent": norm,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", nargs="?", type=Path, help="Intent JSON file (default: stdin)")
    parser.add_argument("--list", action="store_true", help="List candidate keys as JSON")
    parser.add_argument("--threshold", type=int, default=DEFAULT_THRESHOLD)
    parser.add_argument("--top", type=int, default=0, help="If >0, only emit top N ranked")
    args = parser.parse_args(argv)

    if args.list:
        payload = {
            "candidates": [
                {"key": c["key"], "archi_id": c["archi_id"], "label": c["label"]}
                for c in CANDIDATES
            ]
        }
        print(json.dumps(payload, indent=2))
        return 0

    if args.path is None:
        raw = sys.stdin.buffer.read().decode("utf-8-sig")
        label = "<stdin>"
    else:
        if not args.path.is_file():
            print(f"error: file not found: {args.path}", file=sys.stderr)
            return 2
        raw = args.path.read_text(encoding="utf-8")
        label = str(args.path)

    try:
        data = json.loads(raw)
    except json.JSONDecodeError as e:
        print(f"error: invalid JSON in {label}: {e}", file=sys.stderr)
        return 1

    try:
        result = rank(data, threshold=args.threshold)
    except ValueError as e:
        print(f"error: {e}", file=sys.stderr)
        return 1

    if args.top > 0:
        result = dict(result)
        result["ranked"] = result["ranked"][: args.top]
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
