# 🎙️ Speaq

**Free Neural Text-to-Speech** — Aplikasi web TTS gratis tanpa batas menggunakan suara neural Microsoft Edge.

## ✨ Fitur

- 🌐 Dukungan **Bahasa Indonesia** & **Bahasa Inggris**
- 🎭 Suara neural berkualitas tinggi (Gadis, Ardi, Ava, Andrew, Sonia, dll)
- 🎚️ Kontrol kecepatan bicara (-50% s/d +50%)
- 🎵 Kontrol tinggi nada (-30Hz s/d +30Hz)
- 🔊 Tombol **Tes Suara** untuk preview sebelum generate
- 📥 Unduh hasil langsung sebagai file MP3
- 🌍 UI bilingual (EN/ID) dengan switcher
- 📱 Responsif di desktop & mobile

## 🏗️ Arsitektur

```
speaq/
├── backend/         # FastAPI + edge-tts
│   ├── main.py
│   └── requirements.txt
├── frontend/        # HTML + Tailwind + Vanilla JS
│   └── index.html
├── .gitignore
└── README.md
```

## 🚀 Cara Menjalankan Lokal

### 1. Clone repositori
```bash
git clone https://github.com/USERNAME/speaq.git
cd speaq
```

### 2. Setup Backend
```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

Backend akan berjalan di `http://localhost:8000`  
Dokumentasi API otomatis: `http://localhost:8000/docs`

### 3. Buka Frontend
Buka file `frontend/index.html` di browser.  
Pastikan `API_BASE` di dalam `<script>` mengarah ke `http://localhost:8000`.

## 🔌 API Endpoints

| Method | Endpoint | Deskripsi |
|--------|----------|-----------|
| GET | `/api/voices` | Daftar suara neural (opsional filter `?locale=id-ID`) |
| GET | `/api/test-voice?voice=...` | Sampel audio pendek dari suara tertentu |
| POST | `/api/tts` | Generate TTS (body: `text`, `voice`, `rate`, `pitch`) |

## 📝 Contoh Request

```bash
curl -X POST http://localhost:8000/api/tts \
  -H "Content-Type: application/json" \
  -d '{"text":"Halo dunia","voice":"id-ID-GadisNeural","rate":"+0%","pitch":"+0Hz"}' \
  --output output.mp3
```

## 🛠️ Tech Stack

- **Backend**: Python 3.10+, FastAPI, Uvicorn, edge-tts, Pydantic
- **Frontend**: HTML5, Tailwind CSS (CDN), Vanilla JavaScript

## 📄 Lisensi

MIT License — Bebas digunakan untuk proyek pribadi maupun komersial.
