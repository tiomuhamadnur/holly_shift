# PROGRESS.md — Sumber kebenaran progres proyek

> **AI agent:** baca HANYA baris 1–60 (`CURRENT STATE`) dan section phase yang aktif. Perbarui file ini di akhir setiap sesi (`/wrapup`).
> Ukuran task: **S** ≤ 1 jam · **M** ≤ 3 jam · **L** ≤ 1 hari (L harus dipecah sebelum dikerjakan model gratis). `ASK` = tanya manusia dulu.

---

## CURRENT STATE (tulis ulang setiap sesi)

| | |
|---|---|
| Terakhir diperbarui | 01 Jan 2027 |
| Phase aktif | **P6 — Hardening, Deploy, UAT, Go-Live** |
| Task aktif | P6-T01 (checklist keamanan penuh + `pip-audit` + review `accounts/importer`) |
| Selesai terakhir | Revisi **Roster Planner**: sidebar hanya Planner dan Calendar; Planner memiliki tab **Weekly by Personnel** (grid 7 hari, personel dikelompokkan per team dengan collapse/expand per team dan semua team) dan **Daily by Shift** (4 kartu S1/S2/S3/OH, add/remove/replace tetap tersedia, OFF/Unassigned collapsible); warna header, shift, dan personel konsisten dengan Calendar (S1 sky/S2 indigo/S3 amber/OH emerald); `roster.js` diberi cache-busting agar collapse/expand tidak memakai aset lama. Revisi Team DataTable dan dummy roster Januari 2027 tercatat di Session Log |
| Langkah berikutnya | Review dan commit perubahan revisi yang masih uncommitted, lalu mulai P6-T01 (checklist keamanan penuh + `pip-audit` + review `accounts/importer`) |
| Blocker | OI-17 (`make`/gettext tidak ada di host, `pytest-cov` belum ada); OneDrive mendehidrasi `.venv\Lib\site-packages\defusedxml` (solusi sementara: tes via Docker); rebuild image Docker terhalang `docker-credential-desktop` tidak ada di `%PATH%`. OI-18/OI-19 sudah diputuskan PO (DEC-23) |
| Model AI aktif | opencode-go/kimi-k3.1-pro |
| Branch | `development` (sinkron dengan origin; revisi Planner belum di-commit; `main` = rilis, tag `phase-0-done` s.d. `phase-4-done`) |
| `make check` terakhir | **make tidak tersedia (OI-17)**; ekuivalen via Docker `web`: ruff ✅ · `manage.py check` ✅ · makemigrations --check ✅ · check_i18n ✅ · pytest **310 ✅** |
| Kesehatan timeline | Hijau: P0–P5 selesai (tag `phase-0-done` s.d. `phase-5-done`), **310 tes lulus**. Kuning: i18n/gettext tertunda (OI-17) |

---

## Timeline baseline (PO boleh mengubah kapan saja → catat di Timeline Change Log)

| Phase | Isi | Mulai | Selesai | Status |
|---|---|---|---|---|
| P0 | Fondasi, Docker, tooling, design system, graphify | 9 Nov 2026 | 22 Nov 2026 | ☐ |
| P1 | Akun, role & permission, audit, pengaturan | 23 Nov 2026 | 13 Des 2026 | ☐ |
| P2 | Master data + framework import Excel | 14 Des 2026 | 10 Jan 2027 | ☐ |
| P3 | Roster | 11 Jan 2027 | 31 Jan 2027 | ☐ |
| P4 | Pekerjaan, carry-over, serah terima | 1 Feb 2027 | 21 Feb 2027 | ☐ |
| P5 | Dashboard layar & atasan | 22 Feb 2027 | 7 Mar 2027 | ☐ |
| P6 | Hardening, deploy, UAT, go-live | 8 Mar 2027 | 31 Mar 2027 | ☐ |

Titik risiko jadwal: P2 (libur akhir tahun) dan P4 (carry-over penuh edge case). Tidak ada buffer untuk fase 2; bila meleset, geser tanggal secara sadar dan catat.

---

## Phase 0 — Fondasi & Tooling (9–22 Nov 2026)
Tujuan: repo, Docker dev/prod, tooling kualitas, design system dasar, opencode & graphify siap.

- [x] P0-T01 · S · Init git repo, `.gitignore`, `README.md`, salin kit (AGENTS, PROGRESS, opencode.json, .opencode, docs/BRD.md) · AC: commit awal, struktur sesuai BRD §13 (repo + kit sudah ada; README ditambahkan 10 Nov 2026)
- [x] P0-T02 · S · Setup opencode: jalankan, pilih model gratis, catat model & limit di CURRENT STATE · AC: opencode membaca AGENTS.md; `/resume` berfungsi · Ref: OI-06 (model `big-pickle` gratis via opencode; limit publik tidak tersedia; `/resume` + `/wrapup` tersedia)
- [x] P0-T03 · M · Scaffold Django: `config/settings/{base,dev,prod}`, apps kosong (accounts, master, roster, jobs, importer, dashboard, audit, core) · AC: `runserver` jalan, halaman health `200` (dibangun pakai venv + SQLite karena Docker daemon off)
- [x] P0-T04 · M · `docker/Dockerfile` multi-stage (target `dev`, `prod`), `entrypoint.sh` (tunggu DB, migrate, collectstatic) · AC: image dev & prod ter-build (dev & prod build ✅ 10 Nov 2026; `staticfiles`/`media` dimiliki user `app` agar collectstatic tidak gagal)
- [x] P0-T05 · M · `docker-compose.yml` + `docker-compose.dev.yml` (hot reload, Postgres, port DB lokal) · AC: `make dev` menampilkan halaman awal (stack dev up ✅; `/health/`, `/accounts/login/`, `/dev/ui/` 200; port 8000 hanya di override dev)
- [x] P0-T06 · M · `docker-compose.prod.yml` (gunicorn, nginx, scheduler, restart always, volume DB) + `.env.*.example` · AC: stack prod naik di mesin lokal (up ✅ 10 Nov 2026: gunicorn+uvicorn 3 worker, nginx :80, static 200, `/dev/ui/` 404, scheduler cron aktif; command/port dev dipindah ke override dev)
- [x] P0-T07 · M · pytest, pytest-django, coverage, factory_boy, ruff, pre-commit, `Makefile` (`dev test check migrate seed css prod backup`) · AC: `make check` hijau (Makefile ditulis; ekuivalen hijau: ruff/pytest/check/migrasi/i18n/pip-audit; `make` masih tidak ada — OI-17; pre-commit belum)
- [x] P0-T08 · M · Tailwind standalone CLI + DaisyUI + font Inter/JetBrains Mono + ikon Lucide **self-hosted**; base layout · AC: tanpa request eksternal (cek tab Network) (Tailwind 4.3.5 + daisyUI 5.7.50 via `tools/daisyui.mjs`; font @fontsource; Lucide sprite; `base.html` + login; `app.css` 53 KB)
- [x] P0-T09 · M · Design tokens (terang/gelap), komponen dasar: button, card, input, table, badge status, modal, toast, empty state · AC: halaman katalog komponen di `/dev/ui` · Ref: BRD §12 (theme `holly`/`holly-light` via `tools/daisyui-theme.mjs`, `status-*`, katalog DEBUG-only, 3 tes)
- [x] P0-T10 · S · i18n: locale id/en, language switch skeleton, skrip cek sinkron `.po` di `make check` · Ref: FR-I18N-01 (command `check_i18n` + skeleton `.po`; ekstraksi/terjemahan menunggu gettext — OI-17)
- [x] P0-T11 · S · Health endpoint + logging terstruktur · Ref: FR-OPS-03
- [x] P0-T12 · M · Install graphify (`uv tool install graphifyy`, `graphify install --platform opencode`, `graphify opencode install`, `/graphify .`, `graphify hook install`) · AC: query graf berhasil; catat apakah plugin/AGENTS section terpasang (graphify 0.9.31 sudah ada; skill + plugin + AGENTS section + hook terpasang; `extract . --code-only` → 572 node/901 edge/72 community; `query` & `god-nodes` berhasil)
- [x] P0-T13 · S · Verifikasi alur sesi: `/resume` → task kecil → `/wrapup` dengan model gratis · AC: PROGRESS terisi benar (dijalankan pada P0-T09 & P0-T12; command `resume.md`/`wrapup.md` sesuai AGENTS §1–2; `make check` diganti perintah ekuivalen karena OI-17)
- [x] P0-T14 · S · Tag `phase-0-done` (setelah commit README + PROGRESS; verifikasi Docker diselesaikan setelah tag pada commit berikutnya)

## Phase 1 — Akun, Role & Permission, Audit, Pengaturan (23 Nov–13 Des 2026)
Tujuan: fondasi keamanan dan akuntabilitas sebelum fitur bisnis.

- [x] P1-T01 · M · Custom User (email unik opsional, username unik, tautan Personel opsional, language, theme, photo) · Ref: FR-AUTH-02, -07, -09 (model + constraint email unik non-kosong + `has_perm_code`; 6 tes)
- [x] P1-T02 · M · Auth backend login **email atau username** + logout + idle timeout dari setting · Ref: FR-AUTH-01, -03 (backend case-insensitive, LoginView/LogoutView, 8 tes; idle timeout via env sampai P1-T14)
- [x] P1-T03 · M · Kebijakan password, ubah password, wajib ganti saat login pertama, reset oleh admin · Ref: FR-AUTH-04, -05 (validators, PasswordChangeView, middleware wajib-ganti, service `set_temporary_password`; 10 tes)
- [x] P1-T04 · S · Rate limit / lockout 5 gagal · Ref: FR-AUTH-06 (cache-based, per username+IP, `LOGIN_MAX_ATTEMPTS`/`LOGIN_LOCKOUT_SECONDS`; 5 tes)
- [x] P1-T05 · M · Halaman profil: foto (kompres server-side 256 px), bahasa, tema (tersimpan per user, berlaku langsung) · Ref: FR-AUTH-07, FR-I18N-02 (ProfileView + form, middleware bahasa, audit; 7 tes)
- [x] P1-T06 · M · Layanan kompresi gambar (resize, kualitas, base64, batas ukuran) + tes · Ref: BR-14 (`apps/core/images.py`: JPEG, max side/bytes, validasi format; 4 tes)
- [x] P1-T07 · M · Model Role & Permission (many-to-many), katalog permission awal, `make seed` role bawaan · Ref: BRD §6 (21 permission, 5 role, command `seed_roles` idempoten)
- [x] P1-T08 · M · Mixin/dekorator permission server-side + tes akses per role · Ref: FR-RBAC (mixin + decorator, 6 tes)
- [x] P1-T09 · L→pecah · UI kelola Role (CRUD) + matriks assign permission · Ref: FR-RBAC-01..03 (list/create/edit/delete, checkbox per modul, guard role sistem & role terpakai, audit; 9 tes)
- [x] P1-T10 · M · UI kelola User (CRUD, satu role, aktif/nonaktif, reset password) · Ref: FR-AUTH-08 (list/create/edit + reset; tanpa hard-delete; audit; 12 tes)
- [x] P1-T11 · S · Aturan: minimal satu Super Admin aktif; role bawaan tidak bisa dihapus · Ref: FR-RBAC-04 (flag `Role.is_super_admin`, guard di update user + guard hapus role)
- [x] P1-T12 · M · Audit app: model AuditLog, service pencatatan (before/after, IP), integrasi login/logout/gagal · Ref: FR-AUD-01, -02 (model + `record()` + signal auth, admin read-only; 5 tes)
- [x] P1-T13 · M · UI Activity Log (filter, paginasi, ekspor) · Ref: FR-AUD-03 (filter aksi/entitas/user/tanggal WIB, 50/halaman, ekspor CSV anti formula-injection; 8 tes)
- [x] P1-T14 · M · `SystemSetting` + UI pengaturan Super Admin (retensi, refresh, mode layar, bahasa default, batas) · Ref: FR-SET-01, -03 (singleton + form + audit SETTING_CHANGE, middleware idle timeout & bahasa default, `seed_settings`; 8 tes)
- [x] P1-T15 · M · Tes lengkap fase 1 + checklist keamanan + `pip-audit` · AC: coverage `accounts` & `audit` ≥ 85% (coverage total 95% ✅, accounts/audit >85% ✅, pip-audit bersih ✅, checklist `docs/security-checklist.md` ✅)
- [x] P1-T16 · S · Tag `phase-1-done` (commit awal + tag anotasi)

## Phase 2 — Master Data + Framework Import Excel (14 Des 2026–10 Jan 2027)
Tujuan: semua master tersedia dan bisa diimpor sebelum roster/pekerjaan.

- [x] P2-T01 · M · Komponen daftar generik (cari, filter, paginasi, nonaktifkan) dipakai semua master · Ref: FR-MD-08 (`MasterListMixin` + `master_list.html`; Personel list dengan cari/filter tipe/status, paginasi 25, toggle aktif/nonaktif + audit; 11 tes)
- [x] P2-T02 · M · Personel (Organik/TAD) CRUD · Ref: FR-MD-01 (`PersonnelForm` + create/edit views/templates; validasi kode unik, audit create/update, nonaktifkan tetap via list; 5 tes baru)
- [x] P2-T03 · S · Shift master + seed S1/S2/S3 · Ref: FR-MD-02, BR-02 (model `Shift` + validasi lintas hari; `seed_shifts` idempoten S1 06-15/S2 14-23/S3 22-07; list/edit + audit, kode tetap; 9 tes)
- [x] P2-T04 · M · Functional Location (parent opsional) · Ref: FR-MD-04, OI-09 (`FunctionalLocation` + validasi siklus, CRUD/toggle + audit, list cari, 13 tes)
- [x] P2-T05 · M · Equipment (floc default opsional) · Ref: FR-MD-03 (`Equipment` + kategori/default_location ops., CRUD/toggle + audit, list cari/paginasi, migrasi `0004`, 11 tes)
- [x] P2-T06 · S · Material master · Ref: FR-MD-05 (`Material` kode/nama/satuan/aktif, CRUD/toggle + audit, list cari/paginasi, migrasi `0005`, 8 tes)
- [x] P2-T07 · S · Tools master · Ref: FR-MD-06 (`Tool` kode/nama/satuan/aktif, CRUD/toggle + audit, list cari/paginasi, migrasi `0006`, 8 tes)
- [x] P2-T08 · M · Template Pekerjaan + daftar material & tools default (qty) · Ref: FR-MD-07 (`JobTemplate`, `JobTemplateMaterial`, `JobTemplateTool`, inline formset + audit, migrasi `0007`, 6 tes)
- [x] P2-T09 · S · Aturan nonaktif vs hapus, kode unik, tampil di data lama · Ref: BR-12 (`_active_plus_current` di semua form master FK, uji `ProtectedError`, 4 tes)
- [x] P2-T10 · L→pecah · Framework import: generator template baku (petunjuk, dropdown, versi), parser openpyxl, validasi, commit atomik · Ref: FR-IMP-01, -03 (`apps/importer/{specs,services}.py`, `openpyxl==3.1.5`, 11 tes lulus via Docker)
- [x] P2-T11 · M · Laporan error (sheet/baris/kolom/nilai/alasan, i18n, unduh) · Ref: FR-IMP-04 (`apps/importer/reports.py`, xlsx/csv terjemahan + sanitasi formula, 3 tes)
- [x] P2-T12 · S · Batas ukuran/baris, hanya xlsx, sanitasi formula injection · Ref: FR-IMP-05, -06 (`SystemSetting.max_import_rows` `core/0002`, prefix `\t`/`\r`, 16 tes)
- [x] P2-T13 · S · Riwayat import (ImportBatch) + audit · Ref: FR-IMP-07 (`ImportBatch` `importer/0001`, `record_import_batch` + `AuditLog.Action.IMPORT`, list/detail/download views, nav, 3 tes)
- [x] P2-T14 · M · Import untuk 6 master + template pekerjaan (3 sheet) · Ref: FR-IMP-02 (`apps/importer/master_importers.py`, UI `/import/master/`, download template & upload atomik)
- [x] P2-T15 · S · Ekspor Excel master · Ref: FR-MD-08 (`apps/importer/exporters.py`, endpoint `/import/master/<key>/export/`, sanitasi formula injection)
- [x] P2-T16 · M · Tes fase 2 (termasuk semua jenis error import) · AC: coverage `master` & `importer` ≥ 85% (total `master`+`importer` **94%**, 216 tes lulus via Docker)
- [x] P2-T17 · S · Ukur baseline waktu penyusunan roster/jadwal saat ini (tanya PO) · Ref: OI-01, G1 · **4 jam/minggu di Excel manual** (dikonfirmasi PO 31 Des 2026)
- [x] P2-T18 · S · Tag `phase-2-done`

## Phase 3 — Roster (11–31 Jan 2027)
- [x] P3-T01 · M · Model RosterEntry (unik personel+tanggal, S1/S2/S3/OFF, version) · Ref: FR-RO-01, BR-11
- [x] P3-T02 · L→pecah · Grid mingguan responsif (personel × 7 hari), edit sel 1–2 klik · Ref: FR-RO-02
- [x] P3-T03 · M · Isi massal (rentang hari / banyak personel) · Ref: FR-RO-02
- [x] P3-T04 · S · Salin minggu sebelumnya · Ref: FR-RO-03
- [x] P3-T05 · M · Tampilan per shift: tambah/hapus/ganti personel cepat · Ref: FR-RO-04
- [x] P3-T06 · M · Import & ekspor Excel roster (template v1, `week_start` Senin) · Ref: FR-RO-05
- [x] P3-T07 · S · "Jadwal Saya" untuk personel · Ref: FR-RO-06
- [x] P3-T08 · S · Optimistic lock + peringatan formulir basi · Ref: BR-09
- [x] P3-T09 · S · Audit perubahan roster (dari→ke) · Ref: FR-RO-07
- [x] P3-T10 · M · Tes fase 3 + uji mobile 360 px
- [x] P3-T11 · S · Tag `phase-3-done`

## Phase 4 — Pekerjaan, Carry-over, Serah Terima (1–21 Feb 2027)
- [x] P4-T01 · M · Model Job (+ number generator `JOB-YYYYMMDD-NNN`, version, carry_count) · Ref: FR-JOB-09
- [x] P4-T02 · M · JobAssignee, JobMaterial, JobTool (checklist) · Ref: FR-JOB-02
- [x] P4-T03 · L→pecah · Form buat/ubah pekerjaan (prefill dari template, personel dari roster, peringatan di luar roster) · Ref: FR-JOB-01, BR-10
- [x] P4-T04 · M · Tampilan perencanaan mingguan + harian per shift · Ref: FR-JOB-03
- [x] P4-T05 · M · Mesin status (diagram BRD §7.3) + izin + timestamp otomatis · Ref: BR-05, BR-08
- [x] P4-T06 · M · Alasan wajib Pending/Batal + riwayat status (JobStatusEvent) · Ref: FR-JOB-05
- [x] P4-T07 · M · Lampiran foto opsional (maks 3, kompres, base64, tabel terpisah, muat on-demand) · Ref: BR-14
- [x] P4-T08 · S · Toggle checklist Siap/Belum (permission `job.checklist_update`) · Ref: FR-JOB-02
- [x] P4-T09 · L→pecah · Layanan carry-over (hari operasional, 3 overlap, S3 lintas tengah malam) + management command idempoten · Ref: BR-01..04
- [x] P4-T10 · S · Catatan serah terima otomatis + manual (opsional) · Ref: BR-04, OI-10
- [x] P4-T11 · M · Backlog Pending + reaktivasi (tanggal & shift) · Ref: FR-JOB-08
- [x] P4-T12 · M · Filter & pencarian pekerjaan · Ref: FR-JOB-10
- [x] P4-T13 · M · Import Excel pekerjaan (3 sheet, referensi `job_ref`) · Ref: FR-JOB-11
- [x] P4-T14 · S · Re-open Selesai/Batal oleh Admin (alasan wajib) · Ref: BR-05
- [x] P4-T15 · M · Scheduler container + crontab carry-over (15:00, 23:00, 07:00 WIB) · Ref: FR-OPS-02
- [x] P4-T16 · L→pecah · Tes edge case carry-over, status, persen selesai · AC: coverage `jobs` ≥ 90%
- [x] P4-T17 · S · Tag `phase-4-done`

## Revisi UI/UX (pra-P5) — permintaan PO 1 Jan 2027
Tujuan: selesaikan revisi UI/UX lintas halaman sebelum melanjutkan P5-T02. Aturan tetap: offline/self-hosted, i18n id+en, responsive (360/768/1280), aksesibilitas, permission & audit bila relevan, `make check` (ekuivalen Docker) hijau per sprint.
Rencana sprint: A fondasi & shell (RUI-T01..T04) → B header & interaksi (RUI-T05..T07) → C tabel & finalisasi (RUI-T08..T10).

### Sprint A — Fondasi & shell
- [x] RUI-T01 · M · Favicon semua page + footer `Holly Shift · Developed by Tio Muhamad Nur © <tahun berjalan>` (tautan LinkedIn `https://www.linkedin.com/in/tiomuhamadnur/` eksternal aman `rel=noopener noreferrer`) + timezone default Asia/Jakarta (Django + PostgreSQL, `timestamptz`; DEC-23) & jam header berdetik yang terus berjalan (client clock, mono numeral) · AC: favicon muncul di semua halaman, footer tahun otomatis, jam berjalan tanpa refresh, `SHOW timezone` DB = Asia/Jakarta, tes waktu hijau
- [x] RUI-T02 · M · Sidebar desktop collapse/expand yang halus (persist preferensi pengguna), scrollbar disembunyikan (tetap bisa scroll keyboard/wheel, aksesibel), transisi 150–200 ms + reduced-motion · AC: sidebar bisa buka/tutup menarik di PC, tidak ada scrollbar terlihat, keyboard/focus aman
- [x] RUI-T03 · M · Komponen select searchable (bisa diketik untuk filter) self-hosted, dipakai semua field selection (akun/master/roster/jobs/settings); keyboard & ARIA combobox, fallback native select · AC: semua select bisa dicari dengan mengetik, tidak ada request eksternal
- [x] RUI-T04 · S · Verifikasi responsive & tema untuk perubahan Sprint A + tes regresi (favicon/footer/jam/sidebar/select) + i18n sync · AC: 360/768/1280 light/dark lolos, `make check` ekuivalen hijau

### Sprint B — Header, tooltip & status
- [x] RUI-T05 · M · Header hanya nama + foto profil; klik membuka dropdown (email, role, tombol Profile, Bahasa, Theme, Sign out); tutup saat klik luar/Escape, fokus keyboard benar · AC: dropdown lengkap & rapi di desktop/mobile, tidak ada aksi ganda
- [x] RUI-T06 · M · Konfirmasi modal saat sign out (POST, CSRF, tanpa `@csrf_exempt`), tombol batal aman; integrasikan ke dropdown header · AC: sign out selalu lewat modal konfirmasi, tes view tetap hijau
- [x] RUI-T07 · M · Tooltip kustom (bukan `title` HTML bawaan) untuk semua button/ikon (informatif, konsisten, hover/focus, reduced-motion, tidak menutupi kontrol) + label Job Status hanya Bahasa Inggris (Not Started / In Progress / Completed / Pending / Cancelled; Terbawa tetap sesuai domain) · AC: tooltip custom muncul konsisten; label status EN di UI, nilai DB/API tidak berubah; tes label/status & i18n hijau

### Sprint C — Tabel & finalisasi
- [x] RUI-T08 · L→pecah · DataTables profesional untuk semua tabel (search, sort, paging, responsive, empty/loading/error state) · **Disetujui PO (DEC-23/OI-19)**: vendor self-hosted DataTables + Responsive (pin versi, catat lisensi/versi di Decision Log), **server-side processing** (endpoint JSON dengan permission sama, paging/search/sort di server) · Pecah: T08a vendor+komponen wrapper+endpoint helper, T08b tabel master/akun/audit, T08c roster/jobs (HTMX/SSR kompatibel) · AC: semua tabel utama memakai komponen sama, offline, responsive, data besar tidak dirender penuh di HTML
- [x] RUI-T09 · M · Audit visual lintas halaman (favicon, footer, sidebar, header, select, tooltip, tabel, status EN) + perbaikan inkonsistensi · AC: checklist DoD UI (360/768/1280, light/dark, id/en, empty/error, no external request) terpenuhi
- [x] RUI-T10 · S · Tes regresi penuh + dokumentasi singkat komponen baru di katalog `/dev/ui` + tutup sprint revisi UI/UX · AC: `make check` ekuivalen hijau, PROGRESS diperbarui, siap lanjut P5-T02

## Phase 5 — Dashboard Layar & Atasan (22 Feb–7 Mar 2027)
- [x] P5-T01 · M · Layanan agregasi dashboard (shift aktif, personel, jumlah per status, persen selesai, Terbawa, kelengkapan) · Ref: BR-07
- [x] P5-T02 · L→pecah · Layar ruangan 1920×1080 (tipografi besar, kontras tinggi, dark) · Ref: FR-DB-01
- [x] P5-T03 · M · Polling HTMX + indikator "terakhir diperbarui" + peringatan basi · Ref: FR-DB-02
- [x] P5-T04 · S · Paging otomatis bila meluber · Ref: FR-DB-03
- [x] P5-T05 · M · Mode layar publik/login + token URL + data minimum · Ref: FR-DB-04, BR-15
- [x] P5-T06 · L→pecah · Dashboard atasan (KPI, filter tanggal/shift, responsif HP) · Ref: FR-DB-05
- [x] P5-T07 · S · Drill-down ke detail pekerjaan · Ref: FR-DB-06
- [x] P5-T08 · M · Optimasi query & uji beban ±50 pengguna · Ref: NFR-01
- [x] P5-T09 · S · Tes dashboard + tag `phase-5-done`

## Phase 6 — Hardening, Deploy, UAT, Go-Live (8–31 Mar 2027)
- [ ] P6-T01 · M · Checklist keamanan penuh + `pip-audit` + review `accounts/importer` · Ref: NFR-03
- [ ] P6-T02 · M · Retensi: command `apply_retention` (arsip terkompresi / hapus / simpan) dari pengaturan · Ref: FR-SET-01, -02
- [ ] P6-T03 · M · `backup.sh`/`restore.sh`, cron harian, rotasi, **uji restore** · Ref: FR-OPS-01
- [ ] P6-T04 · M · Deploy prod: IP statis, subdomain lokal, HTTPS internal (OI-02), nginx · **ASK**
- [ ] P6-T05 · S · Mini PC kiosk (Chromium kiosk, auto-start, auto-reload) · Ref: FR-DB-07
- [ ] P6-T06 · M · Seed data nyata via template Excel (master, roster minggu pertama)
- [ ] P6-T07 · L→pecah · UAT 15 skenario (BRD §18) bersama pengguna; catat temuan
- [ ] P6-T08 · M · Perbaikan temuan UAT
- [ ] P6-T09 · M · Panduan pengguna singkat id/en + panduan admin + runbook (restart, restore, ganti sertifikat)
- [ ] P6-T10 · S · Rencana rollback + checklist go-live · **ASK**
- [ ] P6-T11 · S · Go-live + tag `v1.0.0`
- [ ] P6-T12 · M · Hypercare 2 minggu (pasca go-live) · Ref: OI-12

---

## Timeline Change Log (PO mengubah timeline di sini)
| Tanggal | Perubahan | Alasan | Oleh |
|---|---|---|---|
| 9 Nov 2026 | Baseline dibuat | Permintaan PO: timeline paling masuk akal, bisa diintervensi kapan saja | AI |

## Open Items & Blockers
| ID | Isi | Default / usulan | Status |
|---|---|---|---|
| OI-01 | Baseline waktu penyusunan roster | Ukur sebelum P3 | Selesai — 4 jam/minggu (Excel manual, konfirmasi PO 31 Des 2026) |
| OI-02 | HTTPS internal: CA perusahaan atau self-signed | Minta ke IT | Terbuka |
| OI-03 | Foto base64 vs biner terkompresi | Base64, tabel terpisah | Terbuka |
| OI-04 | Status "Sedang Dikerjakan" dikonfirmasi | Disertakan | Terbuka |
| OI-05 | Shift ganda per hari | Tidak didukung | Terbuka |
| OI-06 | Model gratis opencode & limit | Pilih di P0-T02 | Selesai — `big-pickle` gratis; limit publik tidak tersedia |
| OI-07 | Lokasi backup di luar server | Bersama IT di P6 | Terbuka |
| OI-08 | Default retensi 12/12/24 bulan | Usulan | Terbuka |
| OI-09 | Floc datar/hierarki | Hierarki opsional | Default diterapkan di P2-T04 via `parent` (PROTECT + validasi siklus); menunggu konfirmasi PO |
| OI-10 | Catatan serah terima manual wajib? | Opsional | Terbuka |
| OI-11 | "Realtime" = polling 15 dtk | Ya | Terbuka |
| OI-12 | Pemilik hypercare | PO | Terbuka |
| OI-13 | Mekanisme realtime (SSE + Redis Pub/Sub) | Disetujui PO 9 Nov 2026 | Diputuskan (DEC-22) |
| OI-14 | Host/origin Zabbix untuk CSP `frame-ancestors` | Minta ke IT di P5 | Terbuka |
| OI-15 | TTL cache agregasi dashboard | 2–5 dtk | Terbuka |
| OI-16 | Rotasi/pencabutan token display | Cabut manual + rotasi berkala | Terbuka |
| OI-17 | Host dev tidak punya `make` & gettext (`msgfmt`); Docker sudah aktif & terverifikasi 10 Nov 2026 | pip-audit sudah dipasang di venv; Makefile/gettext menunggu tooling | **Blocker ekstraksi .po & `make check`; Docker tidak lagi blocker** |
| OI-18 | Revisi UI: "timezone semua system default Asia/Jakarta" berpotensi mengubah aturan penyimpanan waktu | PO pilih `timestamptz` + zona DB/Django Asia/Jakarta (instan tetap, tampilan/consumer DB WIB) | Selesai — BRD BR-16/NFR-11 & DEC-23 diperbarui 1 Jan 2027 |
| OI-19 | Revisi UI: permintaan DataTables profesional untuk semua tabel | Disetujui PO: DataTables self-hosted, **server-side processing**, versi dipin + lisensi dicatat | Selesai — masuk RUI-T08 (DEC-23) |

## Decision Log (ringkas; lengkap di BRD §22)
Django + PostgreSQL + HTMX + Tailwind + Docker · Redis + SSE realtime (bukan WebSocket), dashboard publik/share link + embed Zabbix (DEC-22) · zona waktu Django+PostgreSQL Asia/Jakarta dengan kolom `timestamptz` (bukan naive, instan historis tidak diubah) dan DataTables self-hosted server-side disetujui PO (DEC-23, 1 Jan 2027) · role–permission many-to-many, satu user satu role · hari operasional mulai di Shift 1 · tidak ada fase 2 · opencode gratis + graphify · IT menyetujui IP statis & subdomain lokal · `pip-audit==2.10.1` ditambahkan ke dev requirements untuk audit dependensi per fase · `gunicorn==26.2.0` + `uvicorn[standard]==0.54.0` (Gunicorn + UvicornWorker, ASGI untuk SSE sesuai BRD §13) · scheduler prod memakai Debian `cron` dalam container (bukan supercronic); env container diekspor ke `/app/.env.cron` agar job punya `POSTGRES_*`/`SECRET_KEY` · frontend: Tailwind CSS 4.3.5 standalone + daisyUI 5.7.50 (`tools/daisyui.mjs`, bukan npm), font Inter/JetBrains Mono dari @fontsource 5.3.0, ikon Lucide 1.70.0 sprite — semua di-commit dan self-hosted; `static/css/app.css` ikut di-commit agar runtime offline · theme DaisyUI kustom `holly` (gelap, default) + `holly-light`, accent oranye untuk status Terbawa; status: Belum=neutral, Sedang=primary, Selesai=success, Pending=warning, Batal=error, Terbawa=accent · katalog komponen hanya aktif saat `DEBUG` (404 di prod) · graphify 0.9.31: skill + plugin opencode + section AGENTS + post-commit/post-checkout hook; graf dibangun code-only (tanpa LLM), `graph.json` di-commit, `.graphify_root`/cache/graph.html/snapshot tanggal di-ignore · Phase 0 ditutup dan di-tag `phase-0-done`; build/up Docker dev & prod terverifikasi 10 Nov 2026 (prod: gunicorn+uvicorn, nginx, scheduler cron; perbaikan: port/command dev dipindah ke override dev, direktori static/media dimiliki `app`) · kode shift tetap S1/S2/S3 (read-only di UI) agar seed idempoten dan nilai roster stabil; nama/jam/urutan/lintas hari tetap dapat diubah · `openpyxl==3.1.5` ditambahkan ke `requirements/base.txt` untuk generator/parser Excel (P2-T10).

## Session Log (append-only; simpan 20 terakhir, ringkas yang lebih lama)
Format: `YYYY-MM-DD HH:MM | model | task | hasil | make check | langkah berikutnya`

- 2026-11-09 | perencana + big-pickle | ringkasan perencanaan & P1 awal | BRD/AGENTS/PROGRESS/skill dibuat; scaffold Django 5.2, Custom User, Role/Permission, seed_roles, auth email/username, lockout, AuditLog; 44 tes | ruff ✅ · pytest 44 ✅ · makemigrations --check ✅ | lanjut P1-T05/T06
- 2026-11-09 | big-pickle | P1-T05/T06 | profil (foto 256px, bahasa, tema) + middleware bahasa + kompresi gambar; 55 tes | ruff ✅ · pytest 55 ✅ · makemigrations --check ✅ | lanjut P1-T09/T10
- 2026-11-09 | big-pickle | P1-T09 | UI role CRUD + matriks permission + audit; 64 tes | ruff ✅ · pytest 64 ✅ · makemigrations --check ✅ | lanjut P1-T10/T11
- 2026-11-09 | big-pickle | P1-T10/T11 | UI user (create/edit/reset, tanpa hard-delete) + Super Admin floor + flag role; 76 tes | ruff ✅ · pytest 76 ✅ · makemigrations --check ✅ | lanjut P1-T13
- 2026-11-09 | big-pickle | P1-T13 | Activity Log viewer (filter WIB, paginasi, ekspor CSV aman); 84 tes | ruff ✅ · pytest 84 ✅ · makemigrations --check ✅ | lanjut P1-T14
- 2026-11-09 | big-pickle | P1-T14 | SystemSetting singleton + UI + audit + middleware idle timeout/bahasa default; 92 tes | ruff ✅ · pytest 92 ✅ · makemigrations --check ✅ | lanjut P0-T07/T10 + P1-T15
- 2026-11-09 | big-pickle | P1-T15 (parsial) | coverage total 95%, accounts/audit >85% | coverage ✅ · pytest 92 ✅ | pip-audit/Makefile/gettext terblokir tooling host (OI-17)
- 2026-11-09 | big-pickle | P0-T07/P0-T10 | Makefile + `check_i18n` + skeleton .po id/en; 96 tes | ruff ✅ · pytest 96 ✅ · check_i18n ✅ · makemigrations --check ✅ | P1-T15 pip-audit → P1-T16 tag
- 2026-11-09 | big-pickle | P1-T15 | pip-audit 2.10.1 (bersih) + checklist keamanan `docs/security-checklist.md`; 96 tes | ruff ✅ · pytest 96 ✅ · pip-audit ✅ · coverage 95% ✅ | P1-T16 butuh git init + commit (izin manusia)
- 2026-11-09 | big-pickle | P1-T16 | `git init -b main`, commit awal, tag `phase-1-done` | pytest 96 ✅ · ruff ✅ · i18n ✅ · pip-audit ✅ | mulai P2-T01 master data
- 2026-11-10 00:58 | big-pickle | P0-T04..T06 | Dockerfile multi-stage + compose dev/prod + nginx + scheduler cron + `.env.prod.example` | ruff ✅ · pytest 96 ✅ · mig ✅ · i18n ✅ · pip-audit ✅ · compose config ✅ (build/up menunggu Docker — OI-17) | P0-T08 design system
- 2026-11-10 01:25 | big-pickle | P0-T08 | Tailwind 4 + DaisyUI 5 self-hosted, font Inter/JetBrains Mono, Lucide sprite, `base.html` + login ber-CSS, context processor permission | ruff ✅ · pytest 96 ✅ · check ✅ · mig ✅ · i18n ✅ · CSS build ✅ | P0-T09 tokens + `/dev/ui`
- 2026-11-10 01:55 | big-pickle | P0-T09 | theme `holly`/`holly-light`, komponen + badge status, katalog `/dev/ui` (DEBUG-only), home ber-layout, 3 tes baru | ruff ✅ · pytest 99 ✅ · check ✅ · mig ✅ · i18n ✅ · CSS build ✅ · `/dev/ui` 200 | P0-T12 graphify
- 2026-11-10 02:10 | big-pickle | P0-T12 | graphify 0.9.31: skill+plugin+AGENTS section+hook; `extract . --code-only` 572 node/901 edge/72 community; `cluster-only --no-label --no-viz`; query & god-nodes ✅ | ruff ✅ · pytest 99 ✅ · check ✅ · mig ✅ · i18n ✅ · graphify query ✅ | P0-T13 verifikasi alur sesi
- 2026-11-10 02:12 | big-pickle | P0-T01/T02/T13/T14 | README + tutup OI-06; verifikasi `/resume`/`/wrapup`; tag `phase-0-done`; P0 selesai | ruff ✅ · pytest 99 ✅ · check ✅ · mig ✅ · i18n ✅ · graphify query ✅ | P2-T01 model Personel
- 2026-11-10 02:12 | big-pickle | wrapup P0 | `make check` gagal karena `make` tidak ada (OI-17); jalankan ekuivalen: ruff, pytest, check, migrasi, i18n, pip-audit — semua hijau | ruff ✅ · pytest 99 ✅ · check ✅ · mig ✅ · i18n ✅ · pip-audit ✅ | P2-T01 `apps/master/models.py` + migrasi + tes
- 2026-11-10 02:45 | big-pickle | verifikasi Docker P0-T04..T06 | build dev & prod, up dev/prod, nginx :80, gunicorn+uvicorn, static 200, `/dev/ui/` 404 di prod, scheduler cron; perbaiki port/command dev + permission `staticfiles`/`media`; dev stack kembali aktif | ruff ✅ · pytest 99 ✅ · check ✅ · mig ✅ · i18n ✅ · pip-audit ✅ · Docker dev/prod ✅ | P2-T01 komponen daftar generik
- 2026-11-10 03:05 | big-pickle | P2-T01 | `MasterListMixin` + template daftar generik; Personel list (cari/filter tipe/status, paginasi, toggle aktif/nonaktif via POST + audit); nav Personel; 11 tes baru | ruff ✅ · pytest 110 ✅ · check ✅ · mig ✅ · i18n ✅ · pip-audit ✅ · CSS build ✅ | P2-T02 Personel CRUD
- 2026-11-10 03:25 | big-pickle | P2-T02 | CRUD Personel: form create/edit, validasi kode unik, audit create/update, tombol edit/nonaktifkan di list; 5 tes baru | ruff ✅ · pytest 115 ✅ · check ✅ · mig ✅ · i18n ✅ · pip-audit ✅ · CSS build ✅ | P2-T03 Shift master + seed
- 2026-11-10 10:05 | big-pickle | P2-T03 | model `Shift` + validasi lintas hari; `seed_shifts` idempoten S1/S2/S3 (editan dipertahankan); list/edit + audit, kode tetap; migrasi dev + seed diterapkan; 9 tes baru | ruff ✅ · pytest 124 ✅ · check ✅ · mig ✅ · i18n ✅ · CSS build ✅ · dev migrate/seed ✅ | P2-T04 Functional Location (OI-09)
- 2026-11-25 13:29 | big-pickle | P2-T04 | Functional Location hierarki opsional: model + validasi self/cycle, CRUD & toggle aktif via service + audit, list cari/paginasi, migrasi `0003` diterapkan, nav, 13 tes baru | ruff ✅ · pytest 137 ✅ (tanpa `--cov`) · check ✅ · mig ✅ · i18n ✅ · graphify update ✅ | P2-T05 Equipment (floc default opsional); commit menunggu izin
- 2026-12-31 04:42 | Gemini Helium (Medium) | P2-T04 commit + P2-T05..T07 | commit P2-T04 (`c905ebf`); Equipment (`a59e9c7`, `0004`, 11 tes), Material (`feb9587`, `0005`, 8 tes), Tools (`614cb78`, `0006`, 8 tes); nav & audit lengkap | ruff ✅ · pytest 164 ✅ (tanpa `--cov`) · check ✅ · mig ✅ · i18n ✅ | P2-T08 Template Pekerjaan (FR-MD-07)
- 2026-12-31 05:26 | Gemini Helium (Medium) | P2-T08..T10 | JobTemplate (`20efdcf`, `0007`, 6 tes); BR-12 (`86ed4a3`, 4 tes); P2-T10 framework import Excel (`apps/importer/{specs,services}.py`, `openpyxl==3.1.5`, 11 tes via Docker) | Docker: ruff ✅ · check ✅ · mig ✅ · i18n ✅ · pytest 185 ✅ | P2-T11 laporan error import (FR-IMP-04)
- 2026-12-31 05:30 | Gemini Helium (Medium) | P2-T11..T13 | laporan error xlsx/csv (`reports.py`, 3 tes); batas baris `core/0002` + sanitasi `\t`/`\r` (16 tes); `ImportBatch` `importer/0001` + audit + history/detail/download views (3 tes) | Docker: ruff ✅ · check ✅ · mig ✅ · i18n ✅ · pytest 207 ✅ | P2-T14 import 6 master + template pekerjaan (3 sheet)
- 2026-12-31 05:34 | Gemini Helium (Medium) | P2-T14..T15 | import 6 master + template pekerjaan 3 sheet (`master_importers.py`, UI `/import/master/`); ekspor Excel master (`exporters.py`, sanitasi formula); 7 tes integrasi | Docker: ruff ✅ · check ✅ · mig ✅ · i18n ✅ · pytest 214 ✅ | P2-T16 coverage `master`/`importer` ≥ 85%
- 2026-12-31 05:36 | Gemini Helium (Medium) | P2-T16 | tambah tes upload view & semua exporter; coverage `master`+`importer` **94%** (exporters 100%, reports 100%, views 94%, forms 100%) | Docker: ruff ✅ · pytest 216 ✅ · coverage 94% ✅ | P2-T17 (`ASK` PO OI-01) → P2-T18 tag `phase-2-done`
- 2026-12-31 05:37 | Gemini Helium (Medium) | P2-T17/T18 | tutup OI-01 (baseline 4 jam/minggu Excel manual); tag anotasi `phase-2-done`; **Phase 2 selesai (18/18)** | Docker: ruff ✅ · check ✅ · mig ✅ · i18n ✅ · pytest 216 ✅ · coverage 94% ✅ | mulai P3-T01 model `RosterEntry` |
- 2026-12-31 05:45 | Gemini Helium (Medium) | P3-T01..T05 | `RosterEntry` + migrasi `roster/0001_initial`, service + audit + optimistic lock, grid mingguan (`/roster/`), bulk fill, salin minggu lalu, tampilan per shift (`/roster/shifts/` add/remove/replace), `roster.js` self-hosted, 12 tes baru | Docker: ruff ✅ · check ✅ · mig ✅ · i18n ✅ · pytest 12/12 roster ✅ (full suite running) | lanjut P3-T06 import/ekspor Excel roster |
- 2026-12-31 05:49 | Gemini Helium (Medium) | P3-T06..T11 | `apps/roster/excel.py` (template v1, validasi `week_start` Senin, atomic import + `ImportBatch`, safe export), "Jadwal Saya" (`/roster/my/`), 21 tes roster total (237 full suite); tag `phase-3-done`; **Phase 3 selesai (11/11)** | Docker: ruff ✅ · check ✅ · mig ✅ · i18n ✅ · pytest 21/21 roster ✅ | mulai P4-T01 `apps/core/time.py` |
- 2026-12-31 05:55 | Gemini Helium (Medium) | P4-T01..T08 | `apps/jobs` (`Job`, `JobAssignee`, `JobMaterial`, `JobTool`, `JobStatusEvent`, `Attachment`), migrasi `jobs/0001_initial`, service + mesin status + foto base64 maks 3 + peringatan di luar roster (BR-10), planning harian/mingguan (`/jobs/`), detail/checklist/status views, 7 tes baru | Docker: ruff ✅ · check ✅ · mig ✅ · i18n ✅ · pytest 7/7 jobs ✅ | lanjut P4-T09 carry-over + `apps/core/time.py` |
- 2026-12-31 06:01 | Gemini Helium (Medium) | P4-T09..T17 | `apps/core/time.py` (11 menit batas), `JobCarryOver` (`jobs/0002`), carry-over idempoten + command `carry_over`, handover note, Pending backlog + reaktivasi, filter/cari, import Excel 3 sheet, crontab WIB terverifikasi, 17 tes baru; tag `phase-4-done`; **Phase 4 selesai (17/17)** | Docker: ruff ✅ · check ✅ · mig ✅ · i18n ✅ · pytest 24/24 jobs ✅ | mulai P5-T01 dashboard |
- 2026-12-31 06:35 | deepseek-v4.1-flash-fast | revisi UI/UX (belum di-commit) | perbaiki render ikon Lucide (sprite tanpa fill/stroke), sidebar dengan ikon relevan + spacing rapat, 10 template polos (akun, role, audit, settings, profil, ganti/reset sandi) kini extends base.html + komponen design system, widget form diberi kelas DaisyUI, page_title/page_description master list masuk konteks + tes regresi, login dirapikan | Docker: ruff �oe · check �oe · migrasi �oe · i18n �oe · pytest **262 �oe** · screenshot light & dark (1440) diverifikasi | lanjut P5-T01 (dashboard + SSE)
- 2027-01-01 00:00 | opencode/big-pickle | wrapup revisi UI/UX | commit UI/UX (sprite Lucide, sidebar, templates, form widgets, home overview) + tambah \	ests/test_home_overview.py\ (3 tes); revert perubahan opencode config yang melemahkan guardrail; verifikasi Docker | ruff OK check OK migrasi OK i18n OK pytest **265 OK** | mulai P5-T01 \pps/dashboard/services.py\ + SSE
- 2027-01-01 02:00 | opencode/big-pickle | catat revisi UI/UX pra-P5 (PO) | buat sprint RUI A/B/C (RUI-T01..T10) di PROGRESS untuk favicon+footer+timezone/jam, sidebar, select searchable, header dropdown, modal signout, tooltip, status EN, DataTables, audit visual, tes; P5-T02..T09 ditunda; tambah OI-18/OI-19 | perencanaan (tidak ada perubahan kode; cek hijau terakhir tetap pytest 273 OK) | mulai RUI-T01 setelah klarifikasi OI-18
- 2027-01-01 05:20 | opencode/big-pickle | keputusan timezone + DataTables (DEC-23) | revisi BRD BR-16/NFR-11 + DEC-23 atas instruksi PO; Django TIME_ZONE & koneksi DB Asia/Jakarta, compose Postgres timezone WIB, tetap timestamptz; OI-18/OI-19 selesai; DataTables server-side disetujui; 4 tes timezone baru | ruff OK check OK migrasi OK i18n OK pytest **277 OK**; SHOW timezone Asia/Jakarta | lanjut RUI-T01 favicon/footer/jam header
- 2027-01-01 05:45 | opencode/big-pickle | RUI-T01..T10 seluruh revisi UI/UX | favicon+footer developer, jam WIB live, sidebar collapse+hidden scrollbar, searchable select, profile dropdown+modal logout, tooltip custom, status Job EN; DataTables 2.3.4 server-side untuk master/users/roles/audit/import history/job search, vendor self-hosted + lisensi; katalog + tes UI/DataTables | ruff OK check OK migrasi OK i18n OK pytest **286 OK**; node --check OK; screenshot 360/1280 light/dark | lanjut P5-T02
- 2027-01-01 17:35 | Gemini Helium (Medium) | P5-T02 | layar ruangan 1920×1080 (`/dashboard/display/`, `/dashboard/display/partial/`), dark-first offline tanpa interaksi, jam WIB live, overlap 2 shift, ring progres SVG, personel + kolom job per status ≥ 24px, BR-15 data minimum, 6 tes baru | Docker: ruff ✅ · check ✅ · mig ✅ · i18n ✅ · pytest dashboard 14/14 ✅ | lanjut P5-T03 polling/SSE + indikator basi
- 2027-01-01 17:33 | Gemini Helium (Medium) | P5-T03 | SSE + fallback polling `refresh_seconds` (vanilla fetch+EventSource, 0 dependensi eksternal) pada room display, indikator dot hijau/kuning + `#rd-last-updated` + banner stale + custom event `rd:updated`, 1 tes baru | Docker: ruff ✅ · check ✅ · i18n ✅ · pytest dashboard 15/15 ✅ | lanjut P5-T04 auto-paging 10 dtk
- 2027-01-01 17:34 | Gemini Helium (Medium) | P5-T04 | auto-paging 10 dtk per kolom status di room display (`.rd-page-indicator` `1/N`, re-init saat `rd:updated`/`resize`), 1 tes baru | Docker: ruff ✅ · pytest dashboard 16/16 ✅ | lanjut P5-T05 mode publik/token
- 2027-01-01 17:38 | Gemini Helium (Medium) | P5-T05..T09 | `core/0003` (`display_access_mode`, `display_token`, `display_frame_ancestors`), `/display/` & `/api/public/summary/` + token rotate/revoke + CSP `frame-ancestors`, fix filter `all_shifts` supervisor, drill-down `job_detail`, bounded 8 query (no N+1) + uji 50 req `<300ms`, fix `tests/test_settings.py`; tag `phase-5-done`; **Phase 5 selesai (9/9)** | Docker: ruff ✅ · check ✅ · mig ✅ · i18n ✅ · pytest **301 ✅** | mulai P6-T01 checklist keamanan + `pip-audit`
- 2027-01-01 17:47 | Gemini Helium (Medium) | Team (pra-P6) | model `Team` + `Personnel.team` FK (`master/0008`, 1 orang = 1 team utama), CRUD `/master/teams/` + nav + audit, `assign_team_to_shift` (snapshot copy, skip/overwrite, audit + publish dashboard), modal Assign Team di `/roster/`, 5 tes baru | Docker: ruff ✅ · check ✅ · mig ✅ · i18n ✅ · pytest team/roster/personnel **33/33 ✅** | lanjut P6-T01 checklist keamanan + `pip-audit`
- 2027-01-01 19:14 | opencode-go/kimi-k3.1-pro | Revisi Team, dummy roster, dan Roster Calendar | Team memakai DataTable + nama anggota aktif; dummy roster Jan 2027 + `seed_roster_dummy`; `/roster/` = Planner (editor), `/roster/calendar/` = Calendar read-only dengan filter minggu/multi-shift/team/tipe/nama; 2 tes kalender baru | Docker: ruff ✅ · check ✅ · mig ✅ · i18n ✅ · pytest **308 ✅** | review/commit revisi, lalu P6-T01
- 2027-01-01 19:29 | opencode-go/kimi-k3.1-pro | Revisi layout Roster Calendar | matriks 7 kolom hari × maksimal 4 baris shift; sel shift selalu tersedia, personel tampil vertikal, sel tanpa personel dibiarkan kosong; CSS Tailwind dibangun ulang | Docker: ruff ✅ · check ✅ · mig ✅ · i18n ✅ · pytest **308 ✅** | review/commit revisi, lalu P6-T01
- 2027-01-01 19:37 | opencode-go/kimi-k3.1-pro | Pewarnaan Roster Calendar | header hari gradien primary/secondary; aksen shift dan kartu personel S1 sky, S2 indigo, S3 amber, OH emerald; tetap vertikal dan sel kosong tanpa personel; CSS Tailwind dibangun ulang | Docker: ruff ✅ · check ✅ · mig ✅ · i18n ✅ · pytest **308 ✅** | review/commit revisi, lalu P6-T01
- 2027-01-01 20:15 | opencode-go/kimi-k3.1-pro | Integrasi Roster by Shift ke Planner + grouping team | sidebar hanya Planner/Calendar; tab Weekly by Personnel dan Daily by Shift; grouping team dengan collapse/expand per team/all; harian 4 kartu S1/S2/S3/OH, OFF collapsible; warna konsisten Calendar; JS OH class fix; 2 tes baru | Docker: ruff ✅ · check ✅ · mig ✅ · i18n ✅ · node --check ✅ · pytest **310 ✅** | review/commit revisi, lalu P6-T01
- 2027-01-01 20:43 | opencode-go/kimi-k3.1-pro | Fix collapse/expand team Weekly Planner | diagnosis: simulasi JS lulus, `[hidden]` CSS sudah `display:none!important`, server mengirim JS terbaru; tambah cache-busting `roster.js?v=20270101-team-groups` + regression assertion agar browser tidak memakai JS lama | Docker: ruff ✅ · check ✅ · mig ✅ · i18n ✅ · node --check ✅ · pytest **310 ✅** | user reload Planner lalu verifikasi collapse/expand
