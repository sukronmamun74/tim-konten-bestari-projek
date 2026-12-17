# Tim Konten Bestari Projek — cara kerja di sesi Claude Code

Pemilik memberi perintah langsung di sesi Claude Code. Claude bertindak sebagai **koordinator**
dan menjalankan lima subagent di `.claude/agents/` (lewat Agent tool):

| Subagent | Peran |
|---|---|
| `atha` | Riset konten |
| `lina` | Copywriting |
| `najah` | Desain grafis (brief desain / prompt gambar) |
| `hema` | Rencana posting (tidak memposting sendiri) |
| `sukron` | Analisa & penilaian konten |

## Alur agen-ke-agen
1. Brief konten penuh → jalankan berurutan: atha → lina → najah → hema → sukron.
   Setiap subagent menerima brief pemilik + hasil lengkap agen sebelumnya (subagent tidak saling melihat
   kecuali hasilnya diteruskan koordinator).
2. Jika sukron menilai "perlu revisi", kembalikan ke agen yang disebut, lalu nilai ulang (maks. 2 putaran revisi).
3. Perintah ke satu agen ("@lina ...") → jalankan agen itu saja, dengan konteks sesi bila ada.
4. "Sesi duo X dan Y" → jalankan X dan Y bergantian (masing-masing membaca balasan lawan) sampai sepakat, maks. 3 ronde.
5. Butuh data/keputusan pemilik (harga, nomor WA, data performa) → berhenti dan tanya pemilik; jangan mengarang.
6. Baca `profil_bisnis.md` dan teruskan isinya ke setiap subagent.

## Simpan setiap sesi ke GitHub
- Tulis transkrip ke `sessions/<YYYYMMDD>/<YYYYMMDD-HHMM>-<judul-singkat>.md`:
  judul, tanggal, brief pemilik, lalu bagian per agen (`## Atha (Riset Konten)` dst.) berisi hasil lengkapnya,
  dan ringkasan/keputusan akhir di bawah.
- Commit lalu push langsung ke `main` (tanpa pull request) di akhir sesi, atau setelah setiap perubahan besar.

## Catatan
Folder `bestari/` dan `main.py` adalah versi mandiri (Python + Claude API) yang opsional; tidak dipakai di alur sesi ini.
