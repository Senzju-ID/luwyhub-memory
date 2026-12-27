# LuwyHub Memory Provider
Memory Provider untuk mengintegrasikan Hermes Agent dengan LuwyHub Core API.

## Arsitektur
Provider ini menggunakan arsitektur API-First untuk mengakses memori melalui endpoint Core (`/api/v1/memory/`), menjamin isolasi data melalui `SessionGuard` di sisi Core.

## Instalasi
Gunakan `uv` untuk mengelola dependensi:
```bash
uv sync
```

## Konfigurasi
Atur `LUWYHUB_CORE_URL` pada environment Hermes Anda (default: `http://127.0.0.1:30223`).

## Integrasi
Provider didaftarkan secara otomatis saat Hermes memuat plugin di `~/.hermes/plugins/memory/luwyhub-memory/`.
