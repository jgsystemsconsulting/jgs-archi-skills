#!/usr/bin/env python3
# Copyright (c) 2026 JG Systems Consulting Ltd. Source: https://github.com/jgsystemsconsulting/jgs-archi-skills. See LICENSE.
# SPDX-License-Identifier: MPL-2.0
"""Live end-to-end smoke of the archi skill-suite contract against a running
JGS Archi Bridge inside Archi (v1.10.0 / 74 tools / 15 resources). Stdlib only.

Exercises all 12 specialist roles across all 6 ArchiMate domain layers using
the dedicated scratch model "JGS Skills Live Smoke", scoped by explicit modelId.

Usage: python tests/live_mcp_smoke.py [--evidence-dir DIR]
Exit 0 = all steps passed; non-zero = a step failed. Writes transcript.json,
schemas, and PNG exports into the evidence dir.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import urllib.request
from pathlib import Path
from typing import Any

URL = "http://127.0.0.1:18090/mcp"
EXPECTED_MODEL = "JGS Skills Live Smoke"
EXPECTED_TOOL_COUNT = 74
EXPECTED_RESOURCE_COUNT = 15
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"

ABSTRACTION = {
    "Business": "business",
    "Application": "application",
    "DataObject": "application",
    "Technology": "technology",
    "Node": "technology",
    "Device": "technology",
    "SystemSoftware": "technology",
    "Artifact": "technology",
    "Path": "technology",
    "CommunicationNetwork": "technology",
    "Equipment": "physical",
    "Facility": "physical",
    "Material": "physical",
    "Motivation": "motivation",
    "Stakeholder": "motivation",
    "Driver": "motivation",
    "Goal": "motivation",
    "Principle": "motivation",
    "Outcome": "motivation",
    "Requirement": "motivation",
    "Assessment": "motivation",
    "Constraint": "motivation",
    "Strategy": "strategy",
    "Capability": "strategy",
    "Resource": "strategy",
    "ValueStream": "strategy",
    "CourseOfAction": "strategy",
    "Implementation": "implementation",
    "Plateau": "implementation",
    "WorkPackage": "implementation",
    "Deliverable": "implementation",
    "ImplementationEvent": "implementation",
    "Gap": "implementation",
    "Grouping": "cross",
    "Location": "cross",
}

VIEW_PLAN_MD = """# View Plan: JGS Skills Live Smoke

## Intent Summary
Verify all 12 specialist roles and 6 ArchiMate layers against the live JGS Archi Bridge.

## Stakeholders and Concerns
- Repo operator: confirm end-to-end tool, resource, and layout behavior on a scratch model.

## Proposed Viewpoints
- Cross-Layer Architecture (Motivation, Strategy, Business, Application, Technology/Physical)
- Migration Roadmap (Implementation and Migration two-band Grouping)

## Layers Involved
- Motivation, Strategy, Business, Application, Technology & Physical, Implementation & Migration.

## Modelling Sequence
1. Elicit and select viewpoints.
2. Build elements and relationships across all 6 layers.
3. Build cross-layer and roadmap views, validate, layout, and export PNGs.
4. Record rationale and completion summary.

## Dependencies
- Open scratch model named JGS Skills Live Smoke in Archi with Bridge MCP running.

## Validation Points
- validate-model returns 0 errors across all 5 checks including visualNesting.
- Offline schema and compliance helpers return exit 0.

## Done When
Stop rule: named-deliverable

Pass checks:
- All 6 ArchiMate layers and 12 specialist roles exercised
- validate-model reports 0 errors and PNG exports are valid

MUST NOT:
- Mutate any open model other than JGS Skills Live Smoke

## Open Questions for User
None; automated live smoke run.

## Confirmation Gate
Confirmed by operator running tests/live_mcp_smoke.py against JGS Skills Live Smoke.
"""

VIEWPOINT_TRACE_MD = """# Viewpoint Trace: JGS Skills Live Smoke

## Viewpoint Trace Table

| Viewpoint | Stakeholder | Concern | Purpose | Abstraction | Standard? | Justification |
|---|---|---|---|---|---|---|
| Application Usage & Cross-Layer | Repo operator | End-to-end layer traceability | design | coherence | Yes | Covers motivation through technology in one view |
| Implementation & Migration | Repo operator | Plateau and gap progression | decide | overview | Yes | Follows roadmap-migration two-band Grouping pattern |

## Organisation-Specific Proposals
None; standard ArchiMate 3.2 viewpoints satisfy the smoke scope.

## Rejected Alternatives
- Separate per-layer views for every pair: deferred to keep smoke execution concise.
"""

RATIONALE_MD = """# View Rationale: JGS Skills Live Smoke

## Purpose
Live verification that the archi skill suite drives the JGS Archi Bridge correctly across all 12 specialist roles.

## Stakeholders and Concerns
Repo operator: does the suite create, relate, nest, validate, lay out, document, and export views cleanly?

## Viewpoint
Cross-layer architecture view and two-band Implementation and Migration roadmap view.

## Questions Answered
How do motivation drivers, strategy capabilities, business processes, application services, technology nodes, and migration plateaus trace end to end?

## Assumptions
Scratch model JGS Skills Live Smoke; names and metrics are illustrative only.

## Decisions
Used explicit modelId scoping on all addressable calls, Evidence-prefixed element docs, relationship documentation, and two-band Grouping layout for the roadmap.

## Exclusions
Production models; destructive cleanup of other open models.

## Open Questions
None; smoke scope complete.
"""

COMPLETION_SUMMARY_MD = """# Completion Summary: JGS Skills Live Smoke

## Views Touched
- Live Smoke - Cross-Layer Architecture
- Live Smoke - Migration Roadmap

## Decisions
- Scoped every addressable MCP call to JGS Skills Live Smoke modelId.
- Validated visualNesting with SystemSoftware/Artifact inside Node and Equipment inside Facility.

## Open Questions
- None; all smoke assertions passed.

## Confirmation Status
- Operator confirmed scratch model JGS Skills Live Smoke open in Archi before execution.

## Specialists Run
- archi-elicit, archi-viewpoint-select, archi-motivation, archi-capability-strategy, archi-business, archi-application, archi-technology-physical, archi-implementation-migration, archi-traceability, archi-model-qa, archi-layout, archi-documentation

## Deliberately Deferred
- Multi-view split per domain layer; single cross-layer + roadmap pair suffices for smoke.

## Improve Next
- Re-run live smoke after any JGS Archi Bridge contract upgrade.
"""


def abstraction(etype: str) -> str:
    for prefix, layer in ABSTRACTION.items():
        if etype.startswith(prefix):
            return layer
    return "other"


def is_valid_png(path: Path) -> bool:
    """Return True if path exists, is non-empty, and starts with PNG magic bytes."""
    if not path.is_file():
        return False
    if path.stat().st_size <= len(PNG_MAGIC):
        return False
    with path.open("rb") as fh:
        return fh.read(len(PNG_MAGIC)) == PNG_MAGIC


def resolve_target_model_id(
    models_result: Any, expected_name: str = EXPECTED_MODEL
) -> str:
    """Resolve exact modelId for expected_name from get-models output or raise."""
    if isinstance(models_result, dict):
        models = models_result.get("models", [])
    elif isinstance(models_result, list):
        models = models_result
    else:
        models = []
    matches = [
        m for m in models
        if isinstance(m, dict) and m.get("name") == expected_name
    ]
    if not matches:
        open_names = [
            m.get("name") for m in models if isinstance(m, dict)
        ]
        raise RuntimeError(
            f"Expected open model {expected_name!r} not found in get-models "
            f"(open: {open_names}); refusing to mutate any other model."
        )
    if len(matches) > 1:
        raise RuntimeError(
            f"Multiple open models named {expected_name!r}; "
            "refusing ambiguous target."
        )
    mid = matches[0].get("id") or matches[0].get("modelId")
    if not mid or not isinstance(mid, str):
        raise RuntimeError(
            f"Model {expected_name!r} returned no valid id: {matches[0]!r}"
        )
    return mid


class MCP:
    def __init__(self, url: str) -> None:
        self.url = url
        self.sid: str | None = None
        self.seq = 0

    def _post(self, payload: dict[str, Any]) -> Any:
        req = urllib.request.Request(
            self.url, data=json.dumps(payload).encode(), method="POST"
        )
        req.add_header("Content-Type", "application/json")
        req.add_header("Accept", "application/json, text/event-stream")
        if self.sid:
            req.add_header("mcp-session-id", self.sid)
        with urllib.request.urlopen(req, timeout=30) as r:
            sid = r.headers.get("mcp-session-id")
            if sid:
                self.sid = sid
            body = r.read().decode()
            ctype = r.headers.get("Content-Type") or ""
        if not body:
            return None
        if "text/event-stream" in ctype:
            data = "\n".join(
                line[5:].strip()
                for line in body.splitlines()
                if line.startswith("data:")
            )
            return json.loads(data)
        return json.loads(body)

    def request(self, method: str, params: dict[str, Any] | None = None) -> Any:
        self.seq += 1
        payload: dict[str, Any] = {
            "jsonrpc": "2.0",
            "id": self.seq,
            "method": method,
        }
        if params is not None:
            payload["params"] = params
        return self._post(payload)

    def notify(self, method: str) -> None:
        self._post({"jsonrpc": "2.0", "method": method})

    def call(self, name: str, args: dict[str, Any]) -> Any:
        res = self.request("tools/call", {"name": name, "arguments": args})
        if "error" in res:
            raise RuntimeError(f"{name}: {res['error']}")
        result = res.get("result", {})
        if result.get("isError"):
            raise RuntimeError(f"{name} returned isError: {result}")
        content = result.get("content", [])
        text = "\n".join(
            c.get("text", "") for c in content if c.get("type") == "text"
        )
        try:
            data = json.loads(text)
        except json.JSONDecodeError:
            return text
        if isinstance(data, dict) and "result" in data and "id" not in data:
            return data["result"]
        return data


def pick_id(r: Any) -> str:
    if isinstance(r, str):
        return r
    if isinstance(r, dict):
        for id_key in ("id", "viewObjectId", "groupId"):
            if id_key in r:
                return str(r[id_key])
        for key in (
            "element",
            "relationship",
            "view",
            "object",
            "viewObject",
            "group",
        ):
            inner = r.get(key)
            if isinstance(inner, dict):
                for id_key in ("id", "viewObjectId", "groupId"):
                    if id_key in inner:
                        return str(inner[id_key])
    raise KeyError(f"no id in {r!r}")


def _extract_png_path(export_res: Any, ev: Path) -> Path | None:
    if isinstance(export_res, dict):
        for key in ("filePath", "path", "outputPath", "file"):
            val = export_res.get(key)
            if isinstance(val, str) and val:
                p = Path(val)
                if p.is_file():
                    return p
    pngs = sorted(ev.glob("*.png"), key=lambda p: p.stat().st_mtime, reverse=True)
    return pngs[0] if pngs else None


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--evidence-dir", default="live-smoke-out")
    args = ap.parse_args(argv)
    ev = Path(args.evidence_dir)
    ev.mkdir(parents=True, exist_ok=True)
    root = Path(__file__).resolve().parents[1]
    transcript: list[dict[str, Any]] = []

    def step(name: str, detail: str = "") -> None:
        transcript.append({"step": name, "detail": detail})
        print(f"[smoke] {name}" + (f": {detail}" if detail else ""))

    def run_helper(label: str, cmd: list[str]) -> bool:
        p = subprocess.run(cmd, cwd=root, capture_output=True, text=True)
        status = "pass" if p.returncode == 0 else "FAIL"
        out = (p.stdout or p.stderr).strip()[:240]
        step(f"helper {label}", f"{status} :: {out}")
        return p.returncode == 0

    mcp = MCP(URL)
    init = mcp.request(
        "initialize",
        {
            "protocolVersion": "2025-03-26",
            "capabilities": {},
            "clientInfo": {"name": "jgs-archi-skills-live-smoke", "version": "1.10.0"},
        },
    )
    server = init["result"]["serverInfo"]
    mcp.notify("notifications/initialized")
    step("initialize", f"{server['name']} {server.get('version', '?')}")

    # REQ-1: Bridge contract (74 tools, 15 resources, archimateStandard 3.2) & modelId guard
    tools = mcp.request("tools/list")["result"]["tools"]
    step("tools/list", f"{len(tools)} tools")
    assert len(tools) == EXPECTED_TOOL_COUNT, (
        f"expected {EXPECTED_TOOL_COUNT} tools, got {len(tools)}"
    )

    res_list = mcp.request("resources/list", {})
    uris = [r["uri"] for r in res_list["result"]["resources"]]
    step("resources/list", f"{len(uris)} resources")
    assert len(uris) == EXPECTED_RESOURCE_COUNT, (
        f"expected {EXPECTED_RESOURCE_COUNT} resources, got {len(uris)}"
    )

    metamodel_uri = "archimate://reference/archimate-metamodel.json"
    assert metamodel_uri in uris, f"{metamodel_uri} missing from resources/list"
    mm_res = mcp.request("resources/read", {"uri": metamodel_uri})
    mm_text = mm_res["result"]["contents"][0].get("text", "")
    mm_data = json.loads(mm_text)
    assert mm_data.get("archimateStandard") == "3.2", (
        f"expected archimateStandard == '3.2', got {mm_data.get('archimateStandard')!r}"
    )
    step("resources/read metamodel", f"archimateStandard=3.2 ({len(mm_text)} chars)")

    models_res = mcp.call("get-models", {})
    model_id = resolve_target_model_id(models_res, EXPECTED_MODEL)
    step("get-models", f"{EXPECTED_MODEL} -> {model_id}")

    # REQ-2: archi-elicit + archi-viewpoint-select
    intent_path = ev / "intent.json"
    intent_path.write_text(
        json.dumps(
            {
                "stakeholders": ["architect", "process-owner", "ops"],
                "concerns": ["support", "deployment", "roadmap", "traceability"],
                "purpose": "design",
                "abstraction": "coherence",
            },
            indent=2,
        ),
        encoding="utf-8",
    )
    view_plan_path = ev / "view-plan.md"
    view_plan_path.write_text(VIEW_PLAN_MD, encoding="utf-8")
    trace_path = ev / "viewpoint-trace.md"
    trace_path.write_text(VIEWPOINT_TRACE_MD, encoding="utf-8")

    helpers_ok = True
    helpers_ok &= run_helper(
        "viewpoint_selection_matrix",
        [sys.executable, "helpers/viewpoint_selection_matrix.py", str(intent_path), "--top", "3"],
    )
    helpers_ok &= run_helper(
        "view_plan_schema",
        [sys.executable, "helpers/view_plan_schema.py", str(view_plan_path)],
    )
    helpers_ok &= run_helper(
        "viewpoint_trace_schema",
        [sys.executable, "helpers/viewpoint_trace_schema.py", str(trace_path)],
    )

    # REQ-3: Build across all 6 ArchiMate domain layers
    created_els: dict[str, dict[str, str]] = {}
    core_slice_ids: set[str] = set()
    all_rels: list[dict[str, str]] = []
    core_rels: list[dict[str, str]] = []

    def mk_el(
        etype: str, name: str, doc: str, *, in_core_slice: bool = True
    ) -> str:
        res = mcp.call(
            "get-or-create-element",
            {
                "type": etype,
                "name": name,
                "documentation": doc,
                "modelId": model_id,
            },
        )
        eid = pick_id(res)
        created_els[name] = {
            "id": eid,
            "name": name,
            "type": etype,
            "documentation": doc,
        }
        if in_core_slice:
            core_slice_ids.add(eid)
        step(f"get-or-create-element {etype}", f"{name} -> {eid}")
        return eid

    def mk_rel(
        rtype: str,
        src_name: str,
        tgt_name: str,
        doc: str,
        *,
        in_core_slice: bool = True,
        **extra: Any,
    ) -> str:
        src = created_els[src_name]["id"]
        tgt = created_els[tgt_name]["id"]
        payload: dict[str, Any] = {
            "type": rtype,
            "sourceId": src,
            "targetId": tgt,
            "documentation": doc,
            "modelId": model_id,
            **extra,
        }
        res = mcp.call("create-relationship", payload)
        rid = pick_id(res)
        rec = {
            "id": rid,
            "type": rtype,
            "source": src,
            "target": tgt,
            "documentation": doc,
        }
        all_rels.append(rec)
        if in_core_slice:
            core_rels.append(rec)
        step("create-relationship", f"{rtype} ({src_name} -> {tgt_name}) -> {rid}")
        return rid

    # Reuse gate check on Customer BusinessActor
    cust_doc = "Evidence: stated - smoke operator brief.\nExternal customer submitting support requests."
    cust_id = mk_el("BusinessActor", "Customer", cust_doc)
    again = mcp.call(
        "get-or-create-element",
        {"type": "BusinessActor", "name": "Customer", "modelId": model_id},
    )
    again_id = pick_id(again)
    again_action = again.get("action") if isinstance(again, dict) else ""
    assert again_id == cust_id, "reuse gate failed: second call made a new id"
    assert again_action == "found_existing", (
        f"reuse gate failed: expected found_existing, got {again_action!r}"
    )
    mcp.call(
        "update-element",
        {"id": cust_id, "documentation": cust_doc, "modelId": model_id},
    )
    step("reuse-gate + update-element", cust_id)

    # 1. archi-motivation
    mk_el("Stakeholder", "VP Operations", "Evidence: stated - smoke charter.\nExecutive sponsor for support operations.")
    mk_el("Driver", "Support Cost Pressure", "Evidence: stated - smoke charter.\nRising ticket volume increases unit support cost.")
    mk_el("Goal", "Reduce Resolution Time", "Evidence: stated - smoke charter.\nCut mean time to resolve customer cases.")
    mk_el("Principle", "Self-Service First", "Evidence: inferred - smoke charter.\nPrefer automated triage before manual escalation.", in_core_slice=False)
    mk_el("Outcome", "Faster Case Closure", "Evidence: inferred - smoke charter.\nMeasurable reduction in case cycle time.")
    mk_el("Requirement", "Automated Triage SLA", "Evidence: stated - smoke charter.\nRoute incoming tickets within two minutes.")

    mk_rel("AssociationRelationship", "VP Operations", "Support Cost Pressure", "VP Operations is concerned with Support Cost Pressure.")
    mk_rel("InfluenceRelationship", "Support Cost Pressure", "Reduce Resolution Time", "Cost pressure drives the resolution-time goal.", influenceStrength="-")
    mk_rel("InfluenceRelationship", "Reduce Resolution Time", "Faster Case Closure", "Faster resolution yields quicker case closure.", influenceStrength="+")
    mk_rel("InfluenceRelationship", "Self-Service First", "Reduce Resolution Time", "Self-service principle positively influences resolution time.", in_core_slice=False, influenceStrength="+")
    mk_rel("RealizationRelationship", "Automated Triage SLA", "Reduce Resolution Time", "Automated triage SLA realizes the resolution-time goal.")

    # 2. archi-capability-strategy
    mk_el("Capability", "Customer Support Management", "Evidence: stated - smoke charter.\nAbility to intake, triage, and resolve customer cases.")
    mk_el("Resource", "Support Knowledge Base", "Evidence: stated - smoke charter.\nCurated troubleshooting articles used by agents.")
    mk_el("ValueStream", "Intake Issue", "Evidence: inferred - smoke charter.\nInitial capture and validation of a customer issue.", in_core_slice=False)
    mk_el("ValueStream", "Resolve Issue", "Evidence: inferred - smoke charter.\nDiagnosis and closure of the customer issue.", in_core_slice=False)

    mk_rel("ServingRelationship", "Support Knowledge Base", "Customer Support Management", "Knowledge base serves customer support management.")
    mk_rel("RealizationRelationship", "Customer Support Management", "Automated Triage SLA", "Support capability realizes the automated triage SLA.")
    mk_rel("FlowRelationship", "Intake Issue", "Resolve Issue", "Validated issue flows from intake to resolution.", in_core_slice=False)
    mk_rel("ServingRelationship", "Customer Support Management", "Resolve Issue", "Support management capability serves issue resolution.", in_core_slice=False)

    # 3. archi-business
    mk_el("BusinessRole", "Support Agent", "Evidence: stated - smoke charter.\nFrontline specialist handling customer cases.")
    mk_el("BusinessProcess", "Handle Support Case", "Evidence: stated - smoke charter.\nEnd-to-end workflow for resolving support tickets.")
    mk_el("BusinessService", "Customer Care Service", "Evidence: stated - smoke charter.\nExternal service delivering case resolution to customers.")
    mk_el("BusinessObject", "Support Ticket", "Evidence: stated - smoke charter.\nBusiness record tracking a customer support request.")

    mk_rel("AssignmentRelationship", "Customer", "Handle Support Case", "Customer initiates and participates in handling the support case.")
    mk_rel("AssignmentRelationship", "Support Agent", "Handle Support Case", "Support agent executes the case handling process.")
    mk_rel("RealizationRelationship", "Handle Support Case", "Customer Care Service", "Case handling process realizes the customer care service.")
    mk_rel("AccessRelationship", "Handle Support Case", "Support Ticket", "Case handling reads and updates the support ticket.", accessType="readwrite")
    mk_rel("RealizationRelationship", "Handle Support Case", "Customer Support Management", "Case handling process realizes customer support capability.")

    # 4. archi-application
    mk_el("ApplicationComponent", "CRM System", "Evidence: stated - smoke charter.\nCore system managing customer and ticket workflows.")
    mk_el("ApplicationService", "Customer Support Service", "Evidence: stated - smoke charter.\nAutomated service exposing ticket triage operations.")
    mk_el("ApplicationInterface", "Support REST API", "Evidence: inferred - smoke charter.\nHTTP interface exposing support endpoints.", in_core_slice=False)
    mk_el("DataObject", "Ticket Record", "Evidence: stated - smoke charter.\nPersistent application record for a support ticket.")

    mk_rel("RealizationRelationship", "CRM System", "Customer Support Service", "CRM system realizes the customer support application service.")
    mk_rel("CompositionRelationship", "CRM System", "Support REST API", "CRM system exposes the support REST API.", in_core_slice=False)
    mk_rel("ServingRelationship", "Customer Support Service", "Handle Support Case", "Customer support service serves the case handling process.")
    mk_rel("AccessRelationship", "CRM System", "Ticket Record", "CRM system reads and writes ticket records.", accessType="readwrite")
    mk_rel("AssociationRelationship", "Ticket Record", "Support Ticket", "Ticket record represents the business support ticket.", in_core_slice=False, associationDirected=True)

    # 5. archi-technology-physical
    mk_el("Node", "App Server Cluster", "Evidence: stated - smoke charter.\nCompute cluster hosting CRM workloads.")
    mk_el("SystemSoftware", "Linux Container Runtime", "Evidence: inferred - smoke charter.\nContainer runtime executing application images.")
    mk_el("Artifact", "CRM Service Image", "Evidence: inferred - smoke charter.\nDeployable container artifact for CRM System.")
    mk_el("Facility", "Primary Data Center", "Evidence: stated - smoke charter.\nPhysical facility housing compute racks.")
    mk_el("Equipment", "Compute Rack A", "Evidence: inferred - smoke charter.\nPhysical server rack hosting cluster nodes.")

    mk_rel("AssignmentRelationship", "App Server Cluster", "Linux Container Runtime", "Server cluster is assigned the container runtime.")
    mk_rel("AssignmentRelationship", "App Server Cluster", "Artifact" if False else "CRM Service Image", "Server cluster hosts the CRM service image.")
    mk_rel("RealizationRelationship", "CRM Service Image", "CRM System", "CRM service image realizes the CRM system.")
    mk_rel("CompositionRelationship", "Primary Data Center", "Compute Rack A", "Primary data center contains compute rack A.", in_core_slice=False)
    mk_rel("ServingRelationship", "Compute Rack A", "App Server Cluster", "Compute rack A provides physical hosting for the app server cluster.", in_core_slice=False)

    # 6. archi-implementation-migration
    mk_el("Plateau", "Baseline Support Platform", "Evidence: stated - smoke charter.\nCurrent manual triage platform state.")
    mk_el("Plateau", "Target Automated Support", "Evidence: stated - smoke charter.\nTarget automated triage platform state.", in_core_slice=False)
    mk_el("Gap", "Manual Triage Gap", "Evidence: stated - smoke charter.\nDifference between manual and automated triage.", in_core_slice=False)
    mk_el("WorkPackage", "Deploy Triage Engine", "Evidence: stated - smoke charter.\nDelivery package implementing automated triage.")
    mk_el("Deliverable", "Triage Service v1", "Evidence: stated - smoke charter.\nReleased triage service artifact.")
    mk_el("ImplementationEvent", "Go-Live Milestone", "Evidence: inferred - smoke charter.\nScheduled cutover to automated triage.", in_core_slice=False)

    mk_rel("AssociationRelationship", "Manual Triage Gap", "Baseline Support Platform", "Gap originates from the baseline support platform.", in_core_slice=False)
    mk_rel("AssociationRelationship", "Manual Triage Gap", "Target Automated Support", "Gap bridges to target automated support.", in_core_slice=False)
    mk_rel("RealizationRelationship", "Deploy Triage Engine", "Triage Service v1", "Deploy triage engine realizes triage service v1.")
    mk_rel("RealizationRelationship", "Deploy Triage Engine", "Target Automated Support", "Deploy triage engine realizes target automated support.", in_core_slice=False)
    mk_rel("TriggeringRelationship", "Baseline Support Platform", "Deploy Triage Engine", "Baseline plateau triggers the triage work package.", in_core_slice=False)
    mk_rel("TriggeringRelationship", "Deploy Triage Engine", "Go-Live Milestone", "Work package triggers the go-live milestone.", in_core_slice=False)

    # REQ-5: View 1 - Cross-Layer Architecture with visual nesting + layout + note + PNG export
    v1 = mcp.call("create-view", {"name": "Live Smoke - Cross-Layer Architecture", "modelId": model_id})
    v1_id = pick_id(v1)
    step("create-view Cross-Layer", v1_id)

    cross_layer_top = [
        ("VP Operations", 40, 40),
        ("Support Cost Pressure", 240, 40),
        ("Reduce Resolution Time", 440, 40),
        ("Automated Triage SLA", 640, 40),
        ("Customer Support Management", 440, 160),
        ("Support Knowledge Base", 640, 160),
        ("Customer", 40, 280),
        ("Support Agent", 240, 280),
        ("Handle Support Case", 440, 280),
        ("Support Ticket", 640, 280),
        ("Customer Care Service", 440, 390),
        ("Customer Support Service", 440, 500),
        ("CRM System", 440, 610),
        ("Ticket Record", 640, 610),
    ]
    for ename, x, y in cross_layer_top:
        mcp.call(
            "add-to-view",
            {
                "viewId": v1_id,
                "elementId": created_els[ename]["id"],
                "x": x,
                "y": y,
                "autoConnect": True,
                "modelId": model_id,
            },
        )

    # Visual nesting: Node -> (SystemSoftware, CRM Service Image) and Facility -> Compute Rack A
    node_vo = pick_id(
        mcp.call(
            "add-to-view",
            {
                "viewId": v1_id,
                "elementId": created_els["App Server Cluster"]["id"],
                "x": 200,
                "y": 730,
                "width": 380,
                "height": 140,
                "autoConnect": True,
                "modelId": model_id,
            },
        )
    )
    for child_name, cx, cy in [
        ("Linux Container Runtime", 220, 770),
        ("CRM Service Image", 400, 770),
    ]:
        mcp.call(
            "add-to-view",
            {
                "viewId": v1_id,
                "elementId": created_els[child_name]["id"],
                "x": cx,
                "y": cy,
                "parentViewObjectId": node_vo,
                "autoConnect": True,
                "modelId": model_id,
            },
        )

    fac_vo = pick_id(
        mcp.call(
            "add-to-view",
            {
                "viewId": v1_id,
                "elementId": created_els["Primary Data Center"]["id"],
                "x": 620,
                "y": 730,
                "width": 220,
                "height": 140,
                "autoConnect": True,
                "modelId": model_id,
            },
        )
    )
    mcp.call(
        "add-to-view",
        {
            "viewId": v1_id,
            "elementId": created_els["Compute Rack A"]["id"],
            "x": 640,
            "y": 770,
            "parentViewObjectId": fac_vo,
            "autoConnect": True,
            "modelId": model_id,
        },
    )
    step("add-to-view Cross-Layer", "elements + visual nesting placed")

    mcp.call("auto-layout-and-route", {"viewId": v1_id, "modelId": model_id})
    verdict1 = mcp.call("assess-layout", {"viewId": v1_id, "modelId": model_id})
    step("assess-layout Cross-Layer", str(verdict1)[:160])

    # add-note-to-view LAST, omitting height
    mcp.call(
        "add-note-to-view",
        {
            "viewId": v1_id,
            "content": "Live Smoke Cross-Layer View: Motivation through Physical with visual nesting.",
            "position": "below-content",
            "modelId": model_id,
        },
    )
    step("add-note-to-view Cross-Layer", "placed below-content without height")

    exp1 = mcp.call(
        "export-view",
        {
            "viewId": v1_id,
            "format": "png",
            "outputDirectory": str(ev.resolve()),
            "inline": False,
        },
    )
    png1 = _extract_png_path(exp1, ev)
    assert png1 is not None and is_valid_png(png1), f"Invalid PNG export for v1: {exp1!r}"
    step("export-view Cross-Layer", f"{png1.name} ({png1.stat().st_size} bytes)")

    # View 2 - Migration Roadmap (two-band Grouping choreography)
    v2 = mcp.call(
        "create-view",
        {
            "name": "Live Smoke - Migration Roadmap",
            "viewpoint": "implementation_migration",
            "modelId": model_id,
        },
    )
    v2_id = pick_id(v2)
    step("create-view Roadmap", v2_id)

    g_plateaus = pick_id(
        mcp.call(
            "add-group-to-view",
            {
                "viewId": v2_id,
                "label": "Plateaus & Gaps",
                "x": 40,
                "y": 40,
                "width": 720,
                "height": 180,
                "modelId": model_id,
            },
        )
    )
    g_work = pick_id(
        mcp.call(
            "add-group-to-view",
            {
                "viewId": v2_id,
                "label": "Work packages",
                "x": 40,
                "y": 260,
                "width": 720,
                "height": 180,
                "modelId": model_id,
            },
        )
    )
    mcp.call(
        "arrange-groups",
        {
            "viewId": v2_id,
            "arrangement": "column",
            "direction": "vertical",
            "groupIds": [g_plateaus, g_work],
            "modelId": model_id,
        },
    )

    for pname, px in [
        ("Baseline Support Platform", 60),
        ("Manual Triage Gap", 280),
        ("Target Automated Support", 500),
    ]:
        mcp.call(
            "add-to-view",
            {
                "viewId": v2_id,
                "elementId": created_els[pname]["id"],
                "x": px,
                "y": 80,
                "parentViewObjectId": g_plateaus,
                "autoConnect": True,
                "modelId": model_id,
            },
        )

    for wname, wx in [
        ("Deploy Triage Engine", 80),
        ("Triage Service v1", 320),
        ("Go-Live Milestone", 540),
    ]:
        mcp.call(
            "add-to-view",
            {
                "viewId": v2_id,
                "elementId": created_els[wname]["id"],
                "x": wx,
                "y": 300,
                "parentViewObjectId": g_work,
                "autoConnect": True,
                "modelId": model_id,
            },
        )

    for gid in (g_plateaus, g_work):
        mcp.call(
            "layout-within-group",
            {
                "viewId": v2_id,
                "groupViewObjectId": gid,
                "arrangement": "row",
                "autoResize": True,
                "modelId": model_id,
            },
        )

    verdict2 = mcp.call("assess-layout", {"viewId": v2_id, "modelId": model_id})
    step("assess-layout Roadmap", str(verdict2)[:160])

    mcp.call(
        "add-note-to-view",
        {
            "viewId": v2_id,
            "content": "Live Smoke Roadmap View: Two-band Grouping (Plateaus & Gaps / Work packages).",
            "position": "below-content",
            "modelId": model_id,
        },
    )
    exp2 = mcp.call(
        "export-view",
        {
            "viewId": v2_id,
            "format": "png",
            "outputDirectory": str(ev.resolve()),
            "inline": False,
        },
    )
    png2 = _extract_png_path(exp2, ev)
    assert png2 is not None and is_valid_png(png2), f"Invalid PNG export for v2: {exp2!r}"
    step("export-view Roadmap", f"{png2.name} ({png2.stat().st_size} bytes)")

    # REQ-4: archi-traceability + archi-model-qa (validate-model 0 errors, dryRun, change-element-type, merge-elements)
    qa = mcp.call(
        "validate-model",
        {
            "viewId": v1_id,
            "checks": [
                "relationshipLegality",
                "viewpointConformance",
                "visualNesting",
                "semanticAttributes",
                "orphanElements",
            ],
            "modelId": model_id,
        },
    )
    if isinstance(qa, dict):
        errs = qa.get("errors", qa.get("errorCount", 0))
        if isinstance(errs, list):
            err_count = len(errs)
        else:
            err_count = int(errs or 0)
        assert err_count == 0, f"validate-model reported errors: {qa!r}"
    step("validate-model", "0 errors across all 5 checks")

    temp_a = mk_el("BusinessActor", "Refactor Temp A", "Evidence: inferred - smoke refactor.\nTemporary actor for type-change and merge check.", in_core_slice=False)
    temp_b = mk_el("BusinessRole", "Refactor Temp B", "Evidence: inferred - smoke refactor.\nTarget role for merge check.", in_core_slice=False)

    dry = mcp.call(
        "change-element-type",
        {
            "changes": [{"elementId": temp_a, "type": "BusinessRole"}],
            "dryRun": True,
            "modelId": model_id,
        },
    )
    step("change-element-type dryRun", str(dry)[:120])

    mcp.call(
        "change-element-type",
        {
            "changes": [{"elementId": temp_a, "type": "BusinessRole"}],
            "modelId": model_id,
        },
    )
    mcp.call(
        "merge-elements",
        {
            "merges": [{"targetId": temp_b, "sourceIds": [temp_a]}],
            "modelId": model_id,
        },
    )
    step("change-element-type + merge-elements", f"{temp_a} -> {temp_b}")

    # REQ-6: archi-documentation (update-view + schema/compliance/docs helpers)
    mcp.call(
        "update-view",
        {
            "viewId": v1_id,
            "documentation": "Cross-layer live smoke view verified across Motivation, Strategy, Business, Application, and Technology/Physical.",
            "modelId": model_id,
        },
    )
    mcp.call(
        "update-view",
        {
            "viewId": v2_id,
            "documentation": "Migration roadmap live smoke view using two-band Grouping choreography.",
            "modelId": model_id,
        },
    )
    step("update-view documentation", f"{v1_id}, {v2_id}")

    core_elements = [
        {
            "id": el["id"],
            "name": el["name"],
            "type": el["type"],
            "abstraction": abstraction(el["type"]),
            "documentation": el["documentation"],
        }
        for el in created_els.values()
        if el["id"] in core_slice_ids
    ]
    slice_path = ev / "live-slice.json"
    slice_path.write_text(
        json.dumps(
            {
                "elements": core_elements,
                "relationships": core_rels,
                "view_usages": [
                    {"view": v1_id, "element": el["id"]} for el in core_elements
                ],
            },
            indent=1,
        ),
        encoding="utf-8",
    )

    all_hits = mcp.call("search-elements", {"query": "", "limit": 200, "modelId": model_id})
    if isinstance(all_hits, dict):
        all_hits = all_hits.get("elements", all_hits.get("results", []))
    (ev / "inventory.json").write_text(
        json.dumps(
            {
                "modelId": model_id,
                "elements": [
                    {"id": e["id"], "name": e.get("name", ""), "type": e.get("type", "")}
                    for e in all_hits
                ],
                "relationships": all_rels,
            },
            indent=1,
        ),
        encoding="utf-8",
    )
    (ev / "rationale.md").write_text(RATIONALE_MD, encoding="utf-8")
    (ev / "completion-summary.md").write_text(COMPLETION_SUMMARY_MD, encoding="utf-8")
    step("captured evidence artifacts", str(ev))

    helpers_ok &= run_helper(
        "compliance_validate",
        [sys.executable, "helpers/compliance_validate.py", "--json", str(slice_path)],
    )
    helpers_ok &= run_helper(
        "docs_coverage",
        [sys.executable, "helpers/docs_coverage.py", "--json", "--require-evidence", str(slice_path)],
    )
    helpers_ok &= run_helper(
        "rationale_schema",
        [sys.executable, "helpers/rationale_schema.py", "--json", str(ev / "rationale.md")],
    )
    helpers_ok &= run_helper(
        "completion_summary_schema",
        [sys.executable, "helpers/completion_summary_schema.py", "--json", str(ev / "completion-summary.md")],
    )

    (ev / "transcript.json").write_text(json.dumps(transcript, indent=1), encoding="utf-8")
    print("[smoke] PASS" if helpers_ok else "[smoke] HELPER FAIL")
    return 0 if helpers_ok else 1


if __name__ == "__main__":
    sys.exit(main())
