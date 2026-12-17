#!/usr/bin/env python3
"""Tim Konten Bestari Projek - CLI.

Contoh:
  python main.py tim "Buat konten carousel: kenapa Hebel lebih hemat dari bata merah"
  python main.py duo lina najah "Konsep visual reels promo akhir tahun"
  python main.py chat sukron "Tolong analisa data: reach 12rb, 340 like, 18 chat WA"
  python main.py sesi
  python main.py lanjut 20261217-101500
"""
from __future__ import annotations

import argparse
import sys

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

from bestari.agen import muat_tim
from bestari.orkestrator import Orkestrator
from bestari.sesi import Sesi


def main() -> None:
    tim = list(muat_tim())
    ap = argparse.ArgumentParser(description="Tim Konten Bestari Projek - agen ke agen untuk konten Hebel")
    ap.add_argument("--simulasi", action="store_true", help="coba alur tanpa API key")
    ap.add_argument("--otomatis", action="store_true", help="jangan tanya pemilik; berhenti saat butuh keputusan")
    ap.add_argument("--maks", type=int, default=12, help="maksimal giliran agen per putaran (bawaan 12)")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("tim", help="sesi seluruh tim: agen saling oper pekerjaan")
    p.add_argument("brief")
    p.add_argument("--mulai", choices=tim, default="atha")

    p = sub.add_parser("duo", help="buka sesi agen-ke-agen antara dua agen")
    p.add_argument("agen1", choices=tim)
    p.add_argument("agen2", choices=tim)
    p.add_argument("topik")

    p = sub.add_parser("chat", help="ngobrol langsung dengan satu agen (agen lain bisa ikut bila dioper)")
    p.add_argument("agen", choices=tim)
    p.add_argument("pesan")

    sub.add_parser("sesi", help="daftar semua sesi tersimpan")

    p = sub.add_parser("lanjut", help="lanjutkan sesi lama")
    p.add_argument("id")
    p.add_argument("--pesan")
    p.add_argument("--kepada", choices=tim)

    a = ap.parse_args()

    if a.cmd == "sesi":
        daftar = Sesi.daftar()
        if not daftar:
            print("Belum ada sesi.")
        for s in daftar:
            print(f"{s['id']:<55} {s['jenis']:<5} {s['status']:<17} {s['jumlah_pesan']:>3} pesan  {s['judul'][:50]}")
        return

    if a.cmd == "duo" and a.agen1 == a.agen2:
        sys.exit("Pilih dua agen yang berbeda.")

    ork = Orkestrator(simulasi=a.simulasi, interaktif=not a.otomatis, maks_giliran=a.maks)
    if a.cmd == "tim":
        ork.sesi_tim(a.brief, a.mulai)
    elif a.cmd == "duo":
        ork.sesi_duo(a.agen1, a.agen2, a.topik)
    elif a.cmd == "chat":
        ork.sesi_chat(a.agen, a.pesan)
    elif a.cmd == "lanjut":
        ork.lanjut(a.id, a.pesan, a.kepada)


if __name__ == "__main__":
    main()
