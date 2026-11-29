#!/usr/bin/env python3
"""開源整備守門：repo 不得含個人代稱、內部節點代稱、單機絕對路徑。

規則與 ToopowerCourt 同步；模式以字串拼接避免測試檔自我命中。
"""
from __future__ import annotations

import os
import re
import sys
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
_SRC = str(REPO / "src")
if _SRC not in sys.path:
    sys.path.insert(0, _SRC)
TEXT_EXT = {".py", ".md", ".json", ".yaml", ".yml", ".txt", ".toml", ".sh", ".cfg"}
SKIP_DIRS = {".git", "__pycache__", "node_modules", ".venv", "agent-workspace"}

BANNED = (
    (re.compile(r"(?<![A-Za-z0-9])" + "BO" + "B" + r"(?![A-Za-z0-9])"), "個人代稱"),
    (re.compile(r"(?<![A-Za-z0-9])" + "GB" + "1" + r"(?![A-Za-z0-9])"), "內部節點代稱"),
    (re.compile(r"(?<![A-Za-z0-9])" + "aba" + "cus" + r"(?![A-Za-z0-9])", re.I), "內部節點代稱"),
    (re.compile("/Use" + "rs/[A-Za-z][A-Za-z0-9_-]*/"), "單機絕對路徑"),
    (re.compile("~/" + r"Developer/"), "個人開發目錄路徑"),
)


def scan_text(text: str) -> list[tuple[int, str, str]]:
    hits = []
    for ln, line in enumerate(text.splitlines(), 1):
        for rx, label in BANNED:
            for m in rx.finditer(line):
                hits.append((ln, label, m.group(0)))
    return hits


def iter_text_files(root: Path):
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for name in filenames:
            p = Path(dirpath) / name
            if p.suffix.lower() in TEXT_EXT:
                yield p


class OssHygieneTests(unittest.TestCase):
    def test_repo_has_no_internal_or_personal_coupling(self):
        offenders = []
        for p in iter_text_files(REPO):
            if p == Path(__file__):
                continue
            try:
                text = p.read_text(encoding="utf-8")
            except Exception:
                continue
            for ln, label, tok in scan_text(text):
                offenders.append(f"{p.relative_to(REPO)}:{ln} [{label}] {tok}")
        self.assertEqual(offenders, [], "repo 仍含個人代稱／內部節點代稱／單機路徑")

    def test_env_example_documents_safety_keys(self):
        example = (REPO / "env.example").read_text(encoding="utf-8")
        for key in ("DH_SAFE", "DH_ALLOW_SENSITIVE", "DH_SOCKET",
                    "DH_TOKEN_PATH", "DH_AUDIT_LOG", "DH_AGENT_WORKSPACE"):
            self.assertIn(key, example)

    def test_dead_helper_api_is_gone(self):
        from desktop_harness import safety
        self.assertFalse(hasattr(safety, "check_helper_allowed"))


if __name__ == "__main__":
    unittest.main()
