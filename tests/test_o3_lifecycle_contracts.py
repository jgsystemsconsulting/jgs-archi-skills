#!/usr/bin/env python3
# Copyright (c) 2026 JG Systems Consulting Ltd. Source: https://github.com/jgsystemsconsulting/jgs-archi-skills. See LICENSE.
# SPDX-License-Identifier: MPL-2.0
"""Regression checks for O3 lifecycle orchestration, brownfield refactor, and traceability contracts."""
from __future__ import annotations

import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CREATE_PATH = ROOT / "docs" / "CREATE_PATH.md"
ORCH = ROOT / "skills" / "archi-orchestrator" / "SKILL.md"
IMPL = ROOT / "skills" / "archi-implementation-migration" / "SKILL.md"
TRACE = ROOT / "skills" / "archi-traceability" / "SKILL.md"
QA = ROOT / "skills" / "archi-model-qa" / "SKILL.md"
DOCS = ROOT / "skills" / "archi-documentation" / "SKILL.md"


class O3LifecycleContractTests(unittest.TestCase):
    def test_multi_plateau_lifecycle_contracts(self) -> None:
        create_text = CREATE_PATH.read_text(encoding="utf-8")
        orch_text = ORCH.read_text(encoding="utf-8")
        impl_text = IMPL.read_text(encoding="utf-8")
        docs_text = DOCS.read_text(encoding="utf-8")

        for text, label in (
            (create_text, "CREATE_PATH"),
            (orch_text, "archi-orchestrator"),
            (impl_text, "archi-implementation-migration"),
        ):
            for marker in (
                "archimate://recipes/roadmap-migration",
                "Plateau",
                "Gap",
                "WorkPackage",
                "Deliverable",
                "ImplementationEvent",
                "Baseline",
                "Target",
            ):
                self.assertIn(marker, text, msg=f"{label} missing {marker}")

        for marker in (
            "Plateaus & Gaps",
            "Work packages",
            "arrange-groups",
            "layout-within-group",
            "parentViewObjectId",
            "detect-hub-elements",
            "AssociationRelationship",
            "RealizationRelationship",
        ):
            self.assertIn(marker, impl_text, msg=f"archi-implementation-migration missing {marker}")

        for marker in ("Baseline", "Target", "Assumptions", "Decisions"):
            self.assertIn(marker, docs_text, msg=f"archi-documentation missing {marker}")

    def test_brownfield_refactor_contracts(self) -> None:
        create_text = CREATE_PATH.read_text(encoding="utf-8")
        orch_text = ORCH.read_text(encoding="utf-8")
        qa_text = QA.read_text(encoding="utf-8")
        docs_text = DOCS.read_text(encoding="utf-8")

        for text, label in (
            (create_text, "CREATE_PATH"),
            (orch_text, "archi-orchestrator"),
            (qa_text, "archi-model-qa"),
            (docs_text, "archi-documentation"),
        ):
            for marker in (
                "nl_change_impact",
                "affected_elements",
                "dryRun: true",
                "change-element-type",
                "change-relationship-type",
                "merge-elements",
                "idMap",
                "relationshipIdMap",
                "validate-model",
            ):
                self.assertIn(marker, text, msg=f"{label} missing {marker}")

        for text, label in (
            (create_text, "CREATE_PATH"),
            (orch_text, "archi-orchestrator"),
            (qa_text, "archi-model-qa"),
        ):
            for marker in (
                "BatchClosingCommand",
                "doublePlacements",
                "remove-from-view",
                "begin-batch",
                "end-batch",
            ):
                self.assertIn(marker, text, msg=f"{label} missing {marker}")

        self.assertIn("BATCH_ALREADY_ACTIVE", create_text)
        self.assertIn("BATCH_ALREADY_ACTIVE", qa_text)

    def test_full_chain_visual_nesting_and_edge_duplication(self) -> None:
        create_text = CREATE_PATH.read_text(encoding="utf-8")
        trace_text = TRACE.read_text(encoding="utf-8")
        qa_text = QA.read_text(encoding="utf-8")

        chain = (
            "Motivation -> Strategy -> Business -> Application -> "
            "Technology/Physical -> Implementation & Migration"
        )
        self.assertIn(chain, create_text)
        self.assertIn(chain, trace_text)

        for text, label in (
            (create_text, "CREATE_PATH"),
            (trace_text, "archi-traceability"),
            (qa_text, "archi-model-qa"),
        ):
            for marker in (
                "visualNesting",
                "targetId",
                "relatedId",
                "conceptId",
                "Grouping",
                "get-view-contents",
                "CompositionRelationship",
                "AggregationRelationship",
                "AssignmentRelationship",
                "RealizationRelationship",
                "SpecializationRelationship",
                "delete-relationship",
            ):
                self.assertIn(marker, text, msg=f"{label} missing {marker}")


if __name__ == "__main__":
    unittest.main()
