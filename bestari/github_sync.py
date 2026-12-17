"""Commit & push otomatis setiap sesi ke GitHub."""
from __future__ import annotations

import os
import subprocess
import time
from pathlib import Path

from .agen import ROOT


def _git(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True)


def simpan_ke_github(folder: Path, pesan_commit: str) -> str:
    if os.getenv("BESTARI_AUTO_GIT", "1") == "0":
        return "Auto-git dimatikan (BESTARI_AUTO_GIT=0)."
    if _git("rev-parse", "--is-inside-work-tree").returncode != 0:
        return "Bukan repositori git - sesi hanya disimpan lokal."
    _git("add", str(folder.relative_to(ROOT)))
    if _git("diff", "--cached", "--quiet").returncode == 0:
        return "Tidak ada perubahan untuk di-commit."
    c = _git("commit", "-m", pesan_commit)
    if c.returncode != 0:
        return f"Commit gagal: {c.stderr.strip()}"
    if not _git("remote").stdout.strip():
        return "Tersimpan di commit lokal (belum ada remote GitHub)."
    branch = _git("rev-parse", "--abbrev-ref", "HEAD").stdout.strip()
    for i in range(4):
        p = _git("push", "-u", "origin", branch)
        if p.returncode == 0:
            return f"Tersimpan & di-push ke GitHub (branch {branch})."
        time.sleep(2 ** (i + 1))
    return f"Commit lokal berhasil, push gagal: {p.stderr.strip()}"
