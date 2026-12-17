# Tim Konten Bestari Projek

Sistem **agen-ke-agen** untuk tim konten bisnis bata ringan **Hebel**. Lima agen AI (Claude) bekerja di satu papan diskusi, saling mengoper pekerjaan, saling memberi masukan, dan setiap sesi otomatis tersimpan ke GitHub.

| Agen | Peran | File persona |
|---|---|---|
| **Atha** | Tim Riset Konten | `agents/atha.md` |
| **Lina** | Tim Copywriting | `agents/lina.md` |
| **Najah** | Tim Desain Grafis | `agents/najah.md` |
| **Hema** | Tim Posting | `agents/hema.md` |
| **Sukron** | Analisa Konten | `agents/sukron.md` |

## Cara kerja agen-ke-agen

1. Semua agen membaca **papan diskusi yang sama** (brief pemilik + semua balasan agen).
2. Setiap agen mengakhiri balasannya dengan satu perintah:
   - `@KE: lina` → oper giliran ke agen lain (boleh ke siapa saja, termasuk mengembalikan untuk revisi)
   - `@PEMILIK` → butuh keputusan/data dari kamu
   - `@SELESAI` → pekerjaan tuntas
3. Orkestrator membaca perintah itu dan memanggil agen berikutnya. Alur umum: Atha → Lina → Najah → Hema → Sukron, tapi agen bebas menyimpang (mis. Sukron mengembalikan ke Lina kalau hook-nya lemah).
4. Saat agen memanggil `@PEMILIK`, kamu bisa membalas. Awali dengan `@nama` untuk memilih agen yang menjawab.

## Penyimpanan sesi ke GitHub

Setiap giliran disimpan di `sessions/<tanggal>/<id-sesi>/`:
- `transkrip.md` → enak dibaca langsung di GitHub
- `sesi.json` → data lengkap untuk melanjutkan sesi

Lalu otomatis `git commit` + `git push` (matikan dengan `BESTARI_AUTO_GIT=0`).

## Instalasi

```bash
pip install -r requirements.txt
```

Kredensial Claude API (pilih salah satu):

```bash
ant auth login
```

atau salin `.env.example` menjadi `.env` lalu isi `ANTHROPIC_API_KEY`.

Lengkapi juga `profil_bisnis.md` (area layanan, nomor WA, keunggulan) supaya semua agen paham bisnismu.

## Pemakaian

Sesi seluruh tim (agen saling oper sampai selesai):

```bash
python main.py tim "Buat carousel: kenapa Hebel lebih hemat dari bata merah"
```

Buka sesi agen-ke-agen antara dua agen:

```bash
python main.py duo lina najah "Konsep visual reels promo akhir tahun"
```

Ngobrol langsung dengan satu agen:

```bash
python main.py chat sukron "Analisa: reach 12rb, 340 like, 18 chat WA minggu ini"
```

Lihat daftar sesi, lalu lanjutkan sesi lama:

```bash
python main.py sesi
```

```bash
python main.py lanjut 20261217-101500 --pesan "Ganti CTA ke WhatsApp" --kepada lina
```

Opsi umum (taruh sebelum nama perintah):
- `--simulasi` → coba alur tanpa API key (tidak memanggil Claude)
- `--otomatis` → jangan tanya pemilik; berhenti saat butuh keputusan
- `--maks 12` → batas giliran agen per putaran

Pengaturan lewat `.env`: `BESTARI_MODEL` (bawaan `claude-opus-5-5`), `BESTARI_EFFORT` (`low`/`medium`/`high`), `BESTARI_AUTO_GIT`.

## Pakai di Claude Code

Folder `.claude/agents/` berisi kelima agen sebagai subagent Claude Code. Buka repo ini di Claude Code lalu minta, misalnya: *"Pakai agen atha untuk riset ide konten minggu ini, lalu lina untuk naskahnya."*

## Struktur

```
agents/            persona tiap agen (ubah sesuka hati)
bestari/           mesin orkestrator, penyimpanan sesi, sinkron GitHub
profil_bisnis.md   konteks bisnis yang dibaca semua agen
sessions/          arsip semua sesi (otomatis)
main.py            perintah utama
```
