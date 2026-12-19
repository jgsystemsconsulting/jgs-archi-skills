#!/usr/bin/env python3
# Copyright (c) 2026 JG Systems Consulting Ltd. Source: https://github.com/jgsystemsconsulting/jgs-archi-skills. See LICENSE.
# SPDX-License-Identifier: MPL-2.0
"""NL-change impact planning over a view/element inventory. Stdlib only.

OBJ-6 / RATE-02 offline helper. Deterministic token/keyword match only.
Never mutates a model. Never recreates shared elements — reports must-reuse IDs.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

TOKEN = re.compile(r"[a-z0-9]+", re.I)


def _tokens(text: str) -> set[str]:
    return {t.casefold() for t in TOKEN.findall(text or "") if len(t) > 1}


def plan_impact(note: str, inventory: dict[str, Any]) -> dict[str, Any]:
    """Return impact plan from change note + inventory snapshot."""
    if not isinstance(inventory, dict):
        inventory = {}
    views = inventory.get("views") or []
    if not isinstance(views, list):
        views = []
    elements = inventory.get("elements") or []
    if not isinstance(elements, list):
        elements = []
    note_cf = (note or "").casefold()
    note_toks = _tokens(note)

    views_by_id: dict[str, dict[str, str]] = {}
    affected: list[dict[str, str]] = []
    for v in views:
        if not isinstance(v, dict):
            continue
        vid = str(v.get("id") or "")
        name = str(v.get("name") or "")
        if vid:
            views_by_id[vid] = {"id": vid, "name": name}
        kws = v.get("keywords") or []
        if isinstance(kws, str):
            kws = [kws]
        hay_toks = _tokens(name) | _tokens(" ".join(str(k) for k in kws))
        explicit = False
        if vid and vid.casefold() in note_cf:
            explicit = True
        if name and name.casefold() in note_cf:
            explicit = True
        overlap = note_toks & hay_toks
        strong = any(len(t) >= 4 for t in overlap)
        if explicit or (overlap and strong):
            affected.append({"id": vid, "name": name})

    affected_elements: list[dict[str, str]] = []
    seen_elements: set[str] = set()
    for el in elements:
        if not isinstance(el, dict):
            continue
        eid = str(el.get("id") or "")
        ename = str(el.get("name") or "")
        etype = str(el.get("type") or "")
        el_toks = _tokens(ename)
        explicit_el = (
            (bool(eid) and eid.casefold() in note_cf)
            or (bool(ename) and ename.casefold() in note_cf)
        )
        el_overlap = note_toks & el_toks
        el_strong = any(len(t) >= 4 for t in el_overlap)
        if explicit_el or (el_overlap and el_strong):
            el_key = eid or ename
            if el_key and el_key not in seen_elements:
                seen_elements.add(el_key)
                entry: dict[str, str] = {"id": eid, "name": ename}
                if etype:
                    entry["type"] = etype
                affected_elements.append(entry)
            for raw_vid in el.get("view_ids") or []:
                v_str = str(raw_vid)
                if v_str in views_by_id:
                    affected.append(dict(views_by_id[v_str]))

    seen: set[str] = set()
    uniq: list[dict[str, str]] = []
    for a in affected:
        key = a["id"] or a["name"]
        if key in seen:
            continue
        seen.add(key)
        uniq.append(a)
    affected = sorted(uniq, key=lambda item: (item["id"], item["name"]))
    affected_elements = sorted(
        affected_elements, key=lambda item: (item["id"], item["name"])
    )

    affected_ids = {a["id"] for a in affected if a["id"]}

    must_reuse: list[str] = []
    for el in elements:
        if not isinstance(el, dict):
            continue
        eid = str(el.get("id") or "")
        if not eid or not affected:
            continue
        shared = bool(el.get("shared", False))
        view_ids = [str(x) for x in (el.get("view_ids") or [])]
        multi = len(view_ids) >= 2
        touches = bool(affected_ids & set(view_ids)) if view_ids else False
        if shared and (touches or not view_ids):
            must_reuse.append(eid)
        elif multi and touches:
            must_reuse.append(eid)

    must_reuse = sorted(set(must_reuse))

    exclusions = [
        "Do not delete shared structure to refresh visuals",
        "Do not recreate elements listed in must_reuse_element_ids",
        "Do not auto-apply NL changes without user confirmation (NG-3)",
    ]

    notes: list[str] = []
    if not affected:
        notes.append(
            "no views matched note tokens; refine keywords or name views explicitly"
        )
    if affected and not must_reuse:
        notes.append(
            "no shared elements flagged on affected views; "
            "still reuse by name+type inspect before create"
        )

    return {
        "affected_views": affected,
        "affected_elements": affected_elements,
        "regenerate_scope": [a["id"] or a["name"] for a in affected],
        "must_reuse_element_ids": must_reuse,
        "exclusions": exclusions,
        "notes": notes,
        "change_note": note.strip(),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("note", type=Path, help="path to change-note text file")
    parser.add_argument("inventory", type=Path, help="path to inventory JSON")
    parser.add_argument("--text", action="store_true", help="human-readable output")
    args = parser.parse_args(argv)
    try:
        inventory = json.loads(args.inventory.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"error: cannot read inventory JSON: {exc}", file=sys.stderr)
        return 2
    if not isinstance(inventory, dict):
        print("error: inventory JSON must be an object", file=sys.stderr)
        return 2
    note = args.note.read_text(encoding="utf-8")
    plan = plan_impact(note, inventory)
    if args.text:
        print(
            "affected_views:",
            ", ".join(f"{v.get('id')}({v.get('name')})" for v in plan["affected_views"])
            or "(none)",
        )
        print(
            "affected_elements:",
            ", ".join(
                f"{e.get('id')}({e.get('name')})" for e in plan["affected_elements"]
            )
            or "(none)",
        )
        print("must_reuse:", ", ".join(plan["must_reuse_element_ids"]) or "(none)")
        for n in plan["notes"]:
            print("note:", n)
    else:
        print(json.dumps(plan, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
