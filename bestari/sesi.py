"""Menyimpan setiap sesi sebagai JSON + transkrip Markdown di folder sessions/."""
from __future__ import annotations

import json
import re
from dataclasses import asdict, dataclass, field
from datetime import datetime
from pathlib import Path

from .agen import ROOT

SESSIONS_DIR = ROOT / "sessions"


def _slug(teks: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", teks.lower()).strip("-")
    return s[:40] or "sesi"


@dataclass
class Pesan:
    dari: str          # kode agen atau "pemilik"
    isi: str
    waktu: str = field(default_factory=lambda: datetime.now().isoformat(timespec="seconds"))


@dataclass
class Sesi:
    id: str
    judul: str
    jenis: str                 # "tim" | "duo" | "chat"
    peserta: list[str]
    dibuat: str
    status: str = "berjalan"   # berjalan | menunggu-pemilik | selesai
    pesan: list[Pesan] = field(default_factory=list)

    # --- pembuatan & pemuatan ---
    @classmethod
    def baru(cls, judul: str, jenis: str, peserta: list[str]) -> "Sesi":
        now = datetime.now()
        sid = f"{now:%Y%m%d-%H%M%S}-{_slug(judul)}"
        return cls(sid, judul, jenis, peserta, now.isoformat(timespec="seconds"))

    @classmethod
    def muat(cls, sid: str) -> "Sesi":
        cocok = sorted(SESSIONS_DIR.glob(f"*/{sid}*/sesi.json"))
        if not cocok:
            raise FileNotFoundError(f"Sesi '{sid}' tidak ditemukan")
        data = json.loads(cocok[-1].read_text(encoding="utf-8"))
        data["pesan"] = [Pesan(**p) for p in data["pesan"]]
        return cls(**data)

    @staticmethod
    def daftar() -> list[dict]:
        hasil = []
        for f in sorted(SESSIONS_DIR.glob("*/*/sesi.json")):
            d = json.loads(f.read_text(encoding="utf-8"))
            hasil.append({k: d[k] for k in ("id", "judul", "jenis", "status", "dibuat")} | {"jumlah_pesan": len(d["pesan"])})
        return hasil

    # --- isi ---
    def tambah(self, dari: str, isi: str) -> Pesan:
        p = Pesan(dari, isi)
        self.pesan.append(p)
        return p

    def papan(self, label: dict[str, str]) -> str:
        """Riwayat percakapan sebagai teks untuk dibaca agen."""
        baris = [f"# Sesi: {self.judul}\n"]
        for p in self.pesan:
            baris.append(f"### {label.get(p.dari, p.dari)}\n{p.isi}\n")
        return "\n".join(baris)

    # --- simpan ---
    @property
    def folder(self) -> Path:
        return SESSIONS_DIR / self.id[:8] / self.id

    def simpan(self, label: dict[str, str]) -> Path:
        self.folder.mkdir(parents=True, exist_ok=True)
        d = asdict(self)
        (self.folder / "sesi.json").write_text(json.dumps(d, ensure_ascii=False, indent=2), encoding="utf-8")
        md = [
            f"# {self.judul}",
            "",
            f"- **ID:** `{self.id}`",
            f"- **Jenis sesi:** {self.jenis}",
            f"- **Peserta:** {', '.join(label.get(p, p) for p in self.peserta)}",
            f"- **Dibuat:** {self.dibuat}",
            f"- **Status:** {self.status}",
            "",
            "---",
            "",
        ]
        for p in self.pesan:
            md += [f"## {label.get(p.dari, p.dari)}  ", f"<sub>{p.waktu}</sub>", "", p.isi, ""]
        (self.folder / "transkrip.md").write_text("\n".join(md), encoding="utf-8")
        return self.folder
