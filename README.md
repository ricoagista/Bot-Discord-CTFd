# CTFd Discord Notification Bot

Bot Discord berbasis **Python** untuk platform **CTFd** yang berfungsi menampilkan notifikasi aktivitas CTF secara real-time ke Discord, seperti:

- Welcome message peserta
- Notifikasi solve challenge (First Blood, urutan solve, peringkat & poin)
- Pengumuman (Jarkom) dari panitia

Bot ini dirancang untuk kebutuhan **CTF akademik / internal / kompetisi**, dengan fokus pada keterbacaan, kestabilan, dan kemudahan deployment (Docker-ready).

---

## ✨ Fitur Utama

- 👋 Welcome message otomatis untuk member Discord baru
- 🔔 Notifikasi solve challenge per kategori
- 🥇 Deteksi First Blood, Second Blood, Third Blood
- 📊 Menampilkan peringkat & poin tim (mode normal)
- 🧠 Cache solve (mencegah notifikasi dobel saat bot restart)
- 📢 Command admin untuk broadcast pengumuman (Jarkom)
- ⚙️ Menggunakan CTFd REST API (polling)

---

## 🧱 Arsitektur Singkat

```
CTFd API
   |
   | (polling tiap N detik)
   v
Python Discord Bot
   |
   v
Discord Channels (per kategori)
```

Bot **tidak mengubah data CTFd**, hanya membaca API.

---

## 📸 Contoh Tampilan Bot

### 1️⃣ Welcome Message
![Welcome Message](docs/welcome-message.jpg)

### 2️⃣ Notifikasi Solved Challenge
**First Blood:**
![First Blood](docs/first-blood.jpg)

**Second Blood:**
![Second Blood](docs/second-blood.jpg)

**Third Blood:**
![Third Blood](docs/third-blood.jpg)

**Solved Ke-N (Urutan):**
![Solved Notification](docs/solved-notification.jpg)

### 3️⃣ Jarkom (Pengumuman Panitia)
**Jarkom Dari Panitia:**
![Jarkom Dari Panitia](docs/jarkom-panitia.jpg)

**Jarkom Terkirim:**
![Jarkom Terkirim](docs/jarkom-terkirim.jpg)

---

## 📦 Requirement

- Python **3.9+**
- Discord Bot Token
- CTFd API Token
- Library Python:
  - `discord.py`
  - `aiohttp`

Install dependency:
```bash
pip install discord.py aiohttp
```

---

## ⚙️ Konfigurasi

Semua konfigurasi berada di bagian atas file Python (`app.py`).

```python
DISCORD_TOKEN = "YOUR_DISCORD_BOT_TOKEN"
CTFD_URL = "https://ctf.example.com"
CTFD_API_KEY = "ctfd_xxxxxxxxxxxxxxxxx"
POLL_INTERVAL = 10
```

---

## 🧠 Cache & Anti Double Notif

Bot menggunakan file:
```
solved_cache.json
```

Digunakan untuk mencegah notifikasi dobel saat bot restart.

---

## 🧾 Command Bot

### `!jarkom`
Mengirim pengumuman ke channel announcement.

```text
!jarkom CTF akan ditutup pukul 22.00 WIB.
```

---

## ▶️ Menjalankan Bot

```bash
python app.py
```

---

## 🐳 Menjalankan dengan Docker

```bash
docker compose up -d --build
docker logs -f ctf_notif_bot
```

---

## ⚠️ Catatan Keamanan

❗ Jangan commit token & API key ke repository publik.

---

## 📄 Lisensi

MIT License.

---

## ✍️ Author

**Rico Shandika Jovial Agista**

- GitHub: [@ricoagista](https://github.com/ricoagista)
- LinkedIn: [Rico Shandika Jovial Agista](https://www.linkedin.com/in/ricoshandikajovialagista/)
- Email: ricoagista@gmail.com

---
© 2026 Rico Shandika Jovial Agista. All rights reserved.
