"""Memuat persona agen dari folder agents/ dan memanggil Claude."""
from __future__ import annotations

import os
import re
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
AGENTS_DIR = ROOT / "agents"
PROFIL = ROOT / "profil_bisnis.md"

MODEL = os.getenv("BESTARI_MODEL", "claude-opus-5-5")
EFFORT = os.getenv("BESTARI_EFFORT", "medium")

ATURAN_TIM = """
## Aturan kerja tim (wajib)
Kamu bekerja bersama tim berikut dan boleh saling berinteraksi:
{daftar_tim}

Kamu membaca papan diskusi bersama (riwayat percakapan semua agen dan pemilik).
Kerjakan bagianmu sesuai peranmu, tanggapi pesan yang ditujukan kepadamu, dan boleh
bertanya / memberi masukan / mengembalikan pekerjaan ke agen lain.

Akhiri SETIAP balasan dengan tepat satu baris penutup, salah satu dari:
  @KE: <nama_agen>   -> serahkan giliran ke agen itu (atha, lina, najah, hema, sukron)
  @PEMILIK           -> butuh keputusan/data dari pemilik bisnis
  @SELESAI           -> pekerjaan sesi ini sudah tuntas
Jangan menyerahkan giliran ke dirimu sendiri.
"""


@dataclass
class Agen:
    kode: str       # mis. "atha"
    nama: str       # mis. "Atha"
    peran: str      # mis. "Tim Riset Konten"
    instruksi: str  # isi persona

    @property
    def label(self) -> str:
        return f"{self.nama} ({self.peran})"


def _parse(path: Path) -> Agen:
    teks = path.read_text(encoding="utf-8")
    meta, isi = {}, teks
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", teks, re.S)
    if m:
        for baris in m.group(1).splitlines():
            if ":" in baris:
                k, v = baris.split(":", 1)
                meta[k.strip()] = v.strip()
        isi = m.group(2)
    kode = path.stem.lower()
    return Agen(kode, meta.get("nama", kode.title()), meta.get("peran", ""), isi.strip())


def muat_tim() -> dict[str, Agen]:
    urutan = ["atha", "lina", "najah", "hema", "sukron"]
    tim = {p.stem.lower(): _parse(p) for p in AGENTS_DIR.glob("*.md")}
    return {k: tim[k] for k in sorted(tim, key=lambda k: urutan.index(k) if k in urutan else 99)}


def system_prompt(agen: Agen, tim: dict[str, Agen]) -> str:
    daftar = "\n".join(f"- {a.kode}: {a.label}" for a in tim.values())
    profil = PROFIL.read_text(encoding="utf-8") if PROFIL.exists() else ""
    return f"{agen.instruksi}\n\n{ATURAN_TIM.format(daftar_tim=daftar)}\n\n{profil}"


class OtakClaude:
    """Pemanggil Claude API (Messages API)."""

    def __init__(self) -> None:
        import anthropic

        self._anthropic = anthropic
        self.client = anthropic.Anthropic()  # ANTHROPIC_API_KEY atau `ant auth login`

    def jawab(self, system: str, papan: str, kode: str) -> str:
        with self.client.beta.messages.stream(
            model=MODEL,
            max_tokens=32000,
            system=system,
            thinking={"type": "adaptive"},
            output_config={"effort": EFFORT},
            betas=["server-side-fallback-2026-07-01"],
            fallbacks="default",
            messages=[{"role": "user", "content": papan}],
        ) as stream:
            resp = stream.get_final_message()
        if resp.stop_reason == "refusal":
            return "(Permintaan ini ditolak oleh model.)\n@PEMILIK"
        teks = "".join(b.text for b in resp.content if b.type == "text").strip()
        if resp.stop_reason == "max_tokens":
            teks += "\n\n(Jawaban terpotong karena terlalu panjang.)"
        return teks


class OtakSimulasi:
    """Mode tanpa API key, untuk mencoba alur & penyimpanan GitHub."""

    alur = {"atha": "lina", "lina": "najah", "najah": "hema", "hema": "sukron", "sukron": None}

    def jawab(self, system: str, papan: str, kode: str) -> str:
        nxt = self.alur.get(kode)
        penutup = f"@KE: {nxt}" if nxt else "@SELESAI"
        return f"[SIMULASI] {kode.title()} sudah mengerjakan bagiannya.\n{penutup}"


def baca_penutup(teks: str) -> tuple[str, str | None]:
    """Kembalikan (aksi, target). aksi: 'ke' | 'pemilik' | 'selesai' | 'kosong'."""
    for baris in reversed(teks.strip().splitlines()):
        b = baris.strip().strip("*`").strip()
        if not b:
            continue
        m = re.match(r"@KE\s*:\s*@?(\w+)", b, re.I)
        if m:
            return "ke", m.group(1).lower()
        if re.match(r"@PEMILIK", b, re.I):
            return "pemilik", None
        if re.match(r"@SELESAI", b, re.I):
            return "selesai", None
        break
    return "kosong", None
