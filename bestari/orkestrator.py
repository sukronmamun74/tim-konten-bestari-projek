"""Mesin agen-ke-agen: mengatur giliran bicara antar agen dalam satu sesi."""
from __future__ import annotations

import re

from .agen import Agen, OtakClaude, OtakSimulasi, baca_penutup, muat_tim, system_prompt
from .github_sync import simpan_ke_github
from .sesi import Sesi

WARNA = {"atha": "36", "lina": "35", "najah": "33", "hema": "32", "sukron": "34", "pemilik": "37"}


class Orkestrator:
    def __init__(self, simulasi: bool = False, interaktif: bool = True, maks_giliran: int = 12):
        self.tim: dict[str, Agen] = muat_tim()
        self.otak = OtakSimulasi() if simulasi else OtakClaude()
        self.interaktif = interaktif
        self.maks_giliran = maks_giliran
        self.label = {k: a.label for k, a in self.tim.items()} | {"pemilik": "Pemilik Bisnis"}

    # ---------- tampilan ----------
    def _cetak(self, dari: str, isi: str) -> None:
        w = WARNA.get(dari, "37")
        print(f"\n\033[1;{w}m=== {self.label.get(dari, dari)} ===\033[0m\n{isi}")

    def _simpan(self, sesi: Sesi, catatan: str) -> None:
        folder = sesi.simpan(self.label)
        info = simpan_ke_github(folder, f"Sesi {sesi.jenis}: {sesi.judul} [{catatan}]")
        print(f"\n\033[2m[simpan] {folder.relative_to(folder.parents[2])} - {info}\033[0m")

    # ---------- inti ----------
    def _target_valid(self, sesi: Sesi, dari: str, target: str | None) -> str | None:
        peserta = [p for p in sesi.peserta if p in self.tim]
        if target in peserta and target != dari:
            return target
        if sesi.jenis == "duo":  # dalam sesi duo, giliran selalu ke lawan bicara
            return next(p for p in peserta if p != dari)
        return None

    def _giliran(self, sesi: Sesi, kode: str) -> tuple[str, str | None]:
        agen = self.tim[kode]
        print(f"\n\033[2m... {agen.nama} sedang berpikir ...\033[0m", flush=True)
        jawaban = self.otak.jawab(system_prompt(agen, self.tim), sesi.papan(self.label)
                                  + f"\n\n---\nSekarang giliranmu, {agen.nama}.", kode)
        sesi.tambah(kode, jawaban)
        self._cetak(kode, jawaban)
        return baca_penutup(jawaban)

    def jalankan(self, sesi: Sesi, mulai_dari: str) -> Sesi:
        kode, giliran = mulai_dari, 0
        while True:
            aksi = "pemilik"
            while kode and giliran < self.maks_giliran:
                aksi, target = self._giliran(sesi, kode)
                giliran += 1
                self._simpan(sesi, f"giliran {giliran}: {kode}")
                if aksi in ("pemilik", "selesai"):
                    break
                kode = self._target_valid(sesi, kode, target)
                if kode is None:
                    aksi = "pemilik"
                    break
            if giliran >= self.maks_giliran:
                print(f"\n[!] Batas {self.maks_giliran} giliran tercapai.")

            sesi.status = "selesai" if aksi == "selesai" else "menunggu-pemilik"
            self._simpan(sesi, sesi.status)
            if not self.interaktif:
                return sesi

            kode, pesan = self._tanya_pemilik(sesi)
            if kode is None:
                return sesi
            sesi.status = "berjalan"
            sesi.tambah("pemilik", pesan)
            giliran = 0

    def _tanya_pemilik(self, sesi: Sesi) -> tuple[str | None, str]:
        bawaan = next((p.dari for p in reversed(sesi.pesan) if p.dari in self.tim), sesi.peserta[0])
        print("\n\033[1mPemilik:\033[0m tulis tanggapan (awali '@nama' untuk memilih agen, "
              f"bawaan: {bawaan}). Kosongkan / ketik 'keluar' untuk menutup sesi.")
        try:
            teks = input("> ").strip()
        except EOFError:
            teks = ""
        if not teks or teks.lower() in ("keluar", "exit", "q"):
            print(f"\nSesi ditutup. ID: {sesi.id}  (lanjutkan: python main.py lanjut {sesi.id})")
            return None, ""
        m = re.match(r"@(\w+)\s*(.*)", teks, re.S)
        if m and m.group(1).lower() in self.tim:
            return m.group(1).lower(), m.group(2) or teks
        return bawaan, teks

    # ---------- jenis sesi ----------
    def sesi_tim(self, brief: str, mulai: str = "atha") -> Sesi:
        sesi = Sesi.baru(brief, "tim", list(self.tim))
        sesi.tambah("pemilik", brief)
        return self.jalankan(sesi, mulai)

    def sesi_duo(self, a: str, b: str, topik: str) -> Sesi:
        sesi = Sesi.baru(topik, "duo", [a, b])
        sesi.tambah("pemilik", f"Sesi diskusi khusus antara {self.label[a]} dan {self.label[b]}.\n"
                               f"Topik: {topik}\nDiskusikan berdua sampai menghasilkan keputusan bersama.")
        return self.jalankan(sesi, a)

    def sesi_chat(self, kode: str, pesan: str) -> Sesi:
        sesi = Sesi.baru(pesan, "chat", list(self.tim))
        sesi.tambah("pemilik", pesan)
        return self.jalankan(sesi, kode)

    def lanjut(self, sid: str, pesan: str | None, kepada: str | None) -> Sesi:
        sesi = Sesi.muat(sid)
        print(sesi.papan(self.label))
        if pesan:
            sesi.tambah("pemilik", pesan)
            tujuan = kepada or next((p.dari for p in reversed(sesi.pesan) if p.dari in self.tim), sesi.peserta[0])
            return self.jalankan(sesi, tujuan)
        kode, teks = self._tanya_pemilik(sesi)
        if kode:
            sesi.tambah("pemilik", teks)
            return self.jalankan(sesi, kode)
        return sesi
