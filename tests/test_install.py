#!/usr/bin/env python3
# Copyright (c) 2026 JG Systems Consulting Ltd. Source: https://github.com/jgsystemsconsulting/jgs-archi-skills. See LICENSE.
# SPDX-License-Identifier: MPL-2.0
"""Installer flags: dry-run, list-agents, dest layout, agent targets."""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INSTALL = ROOT / "install.py"


def repo_release_version() -> str:
    text = (ROOT / "RELEASE-INFO.txt").read_text(encoding="utf-8")
    match = re.search(r"^Version:\s*(\d+\.\d+\.\d+)\s*$", text, re.M)
    assert match is not None, "RELEASE-INFO.txt Version field missing or malformed"
    return match.group(1)


def run(
    args: list[str],
    env: dict | None = None,
    install: Path = INSTALL,
) -> subprocess.CompletedProcess:
    e = os.environ.copy()
    if env:
        e.update(env)
    return subprocess.run(
        [sys.executable, str(install), *args],
        capture_output=True,
        text=True,
        cwd=str(ROOT),
        env=e,
    )


class InstallTests(unittest.TestCase):
    def test_list_agents(self) -> None:
        proc = run(["--list-agents"])
        self.assertEqual(proc.returncode, 0, proc.stderr)
        for name in (
            "zcode",
            "claude",
            "codex",
            "gemini",
            "cursor",
            "copilot",
            "openclaw",
        ):
            self.assertIn(name, proc.stdout)

    def test_dry_run_default_zcode(self) -> None:
        proc = run(["--dry-run"])
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("archi-orchestrator", proc.stdout)
        self.assertIn("jgs-upstream-feedback", proc.stdout)
        self.assertIn("[zcode]", proc.stdout)
        self.assertIn("dry-run:", proc.stdout)

    def test_dest_flat_layout(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / "skills"
            proc = run(["--dest", str(dest)])
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertTrue((dest / "archi-orchestrator" / "SKILL.md").is_file())
            self.assertTrue((dest / "archi-elicit" / "SKILL.md").is_file())
            self.assertTrue((dest / "jgs-upstream-feedback" / "SKILL.md").is_file())

    def test_agent_claude_namespaced(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / "claude-skills"
            proc = run(["--agent", "claude", "--dest", str(dest), "--dry-run"])
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertIn("jgs", proc.stdout.replace("\\", "/"))
            self.assertIn("archi-orchestrator", proc.stdout)

    def test_unknown_agent(self) -> None:
        proc = run(["--agent", "nope"])
        self.assertNotEqual(proc.returncode, 0)

    def test_agent_gemini_install_version_matches_release(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / "ext"
            proc = run(["--agent", "gemini", "--dest", str(dest)])
            self.assertEqual(proc.returncode, 0, proc.stderr)
            ext = dest / "jgs-archi-orchestrator"
            self.assertTrue((ext / "GEMINI.md").is_file())
            self.assertTrue((ext / "SKILL.md").is_file())
            manifest = json.loads(
                (ext / "gemini-extension.json").read_text(encoding="utf-8")
            )
            self.assertEqual(manifest["name"], "jgs-archi-orchestrator")
            self.assertEqual(manifest["contextFileName"], "GEMINI.md")
            self.assertEqual(manifest["version"], repo_release_version())

    def test_agent_gemini_healthy_dry_run(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / "ext"
            proc = run(["--agent", "gemini", "--dest", str(dest), "--dry-run"])
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertFalse(dest.exists() and any(dest.iterdir()))

    def test_agent_gemini_missing_release_info_fails_dry_run(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            src_root = Path(tmp) / "src"
            (src_root / "skills").mkdir(parents=True)
            shutil.copy2(INSTALL, src_root / "install.py")
            shutil.copytree(
                ROOT / "skills" / "archi-orchestrator",
                src_root / "skills" / "archi-orchestrator",
            )
            self.assertFalse((src_root / "RELEASE-INFO.txt").exists())
            dest = Path(tmp) / "ext"
            proc = run(
                [
                    "--agent", "gemini",
                    "--skills-root", str(src_root / "skills"),
                    "--dest", str(dest),
                    "--dry-run",
                ],
                install=src_root / "install.py",
            )
            self.assertNotEqual(proc.returncode, 0)
            self.assertIn("RELEASE-INFO.txt", proc.stderr)
            self.assertFalse(dest.exists())

    def test_agent_gemini_refuses_unsafe_overwrite(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            ext = Path(tmp) / "jgs-archi-orchestrator"
            ext.mkdir(parents=True)
            keepme = ext / "keepme.txt"
            keepme.write_text("keep me", encoding="utf-8")
            proc = run(["--agent", "gemini", "--dest", str(tmp)])
            self.assertNotEqual(proc.returncode, 0)
            self.assertIn("refusing to overwrite non-Gemini-extension path", proc.stderr)
            self.assertTrue(keepme.is_file())
            self.assertEqual(keepme.read_text(encoding="utf-8"), "keep me")
            self.assertEqual(sorted(p.name for p in ext.iterdir()), ["keepme.txt"])

    def test_agent_gemini_reinstall_over_prior_extension(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            ext = Path(tmp) / "jgs-archi-orchestrator"
            ext.mkdir(parents=True)
            (ext / "GEMINI.md").write_text("stale", encoding="utf-8")
            (ext / "SKILL.md").write_text("stale", encoding="utf-8")
            (ext / "gemini-extension.json").write_text(
                '{"version": "0.0.0"}', encoding="utf-8"
            )
            (ext / "stale-extra.txt").write_text("leftover", encoding="utf-8")
            proc = run(["--agent", "gemini", "--dest", str(tmp)])
            self.assertEqual(proc.returncode, 0, proc.stderr)
            manifest = json.loads(
                (ext / "gemini-extension.json").read_text(encoding="utf-8")
            )
            self.assertEqual(manifest["version"], repo_release_version())
            self.assertNotEqual(
                (ext / "GEMINI.md").read_text(encoding="utf-8"), "stale"
            )
            self.assertEqual(
                (ext / "SKILL.md").read_text(encoding="utf-8"),
                (ROOT / "skills" / "archi-orchestrator" / "SKILL.md").read_text(
                    encoding="utf-8"
                ),
            )
            self.assertFalse((ext / "stale-extra.txt").exists())

    def test_agent_gemini_empty_dir_dest(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            ext = Path(tmp) / "jgs-archi-orchestrator"
            ext.mkdir()
            proc = run(["--agent", "gemini", "--dest", str(tmp)])
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertTrue((ext / "GEMINI.md").is_file())
            self.assertTrue((ext / "SKILL.md").is_file())
            manifest = json.loads(
                (ext / "gemini-extension.json").read_text(encoding="utf-8")
            )
            self.assertEqual(manifest["version"], repo_release_version())

    def test_agent_gemini_refuses_plain_file_dest(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            ext = Path(tmp) / "jgs-archi-orchestrator"
            ext.write_text("not a directory", encoding="utf-8")
            before = ext.read_text(encoding="utf-8")
            proc = run(["--agent", "gemini", "--dest", str(tmp)])
            self.assertNotEqual(proc.returncode, 0)
            self.assertIn("refusing to overwrite non-Gemini-extension path", proc.stderr)
            self.assertTrue(ext.is_file())
            self.assertEqual(ext.read_text(encoding="utf-8"), before)


if __name__ == "__main__":
    unittest.main()
