# SkinSense - AI Skincare Assistant

SkinSense adalah aplikasi **AI Skincare Assistant** berbasis NLP/LLM yang membantu user memahami kondisi kulit, membuat rutinitas skincare pagi-malam, menjelaskan bahan aktif skincare, dan melakukan screening awal jika terdapat tanda iritasi.

Project ini dibuat untuk UAS mata kuliah **Natural Language Processing (NLP)** dengan tiga library wajib:

- **LangChain**
- **LangGraph**
- **LangSmith**

Model AI yang digunakan adalah **Gemini API**.

---

## 1. Deskripsi Project

SkinSense bukan hanya chatbot biasa. Sistem ini memiliki alur kerja yang terdiri dari beberapa proses:

1. User mengisi profil kulit.
2. User mengirim pertanyaan skincare.
3. Sistem mendeteksi intent pertanyaan.
4. Sistem melakukan safety check untuk mendeteksi tanda bahaya seperti iritasi berat, bengkak, luka, atau perih parah.
5. Jika aman, sistem mengambil konteks dari knowledge base skincare.
6. Sistem membuat jawaban menggunakan Gemini API melalui LangChain.
7. Seluruh proses workflow direkam di LangSmith.

SkinSense hanya memberikan edukasi skincare dan screening awal. Sistem ini **bukan pengganti diagnosis dokter kulit**.

---

## 2. Fitur Utama

### 2.1 Skin Profile

User dapat memilih profil kulit:

- Jenis kulit: normal, berminyak, kering, kombinasi, sensitif, acne-prone
- Masalah utama: jerawat, komedo, bruntusan, kulit kusam, bekas jerawat, iritasi, skin barrier rusak
- Budget: hemat, menengah, bebas

### 2.2 Routine Builder

Sistem dapat membuat rekomendasi rutinitas skincare:

- Routine pagi
- Routine malam
- Produk/bahan yang perlu dihindari
- Catatan keamanan jika diperlukan

### 2.3 Ingredient Guide

Sistem dapat menjelaskan bahan aktif skincare seperti:

- Niacinamide
- Salicylic Acid / BHA
- Retinol
- Vitamin C
- Hyaluronic Acid
- Ceramide
- Sunscreen

### 2.4 Safety Warning

Sistem dapat mendeteksi kata-kata tanda bahaya seperti:

- Bengkak
- Luka
- Bernanah
- Sesak
- Ruam menyebar
- Perih berat
- Terbakar
- Melepuh

Jika terdeteksi, sistem akan masuk ke jalur safety response dan menyarankan user menghentikan produk yang dicurigai serta berkonsultasi ke dokter kulit jika kondisi berat.

### 2.5 Clean Skincare Web UI

Tampilan web dibuat dengan tema clean skincare menggunakan warna:

- Cream
- White
- Soft pink
- Sage green

---

## 3. Teknologi yang Digunakan

| Komponen | Teknologi |
|---|---|
| Frontend | HTML, CSS, JavaScript |
| Backend | Flask |
| LLM | Gemini API |
| Orchestration | LangChain |
| Workflow | LangGraph |
| Observability | LangSmith |
| Environment | Python Virtual Environment |
| Data | Local knowledge base TXT |

---

## 4. Penggunaan Library Wajib

### 4.1 LangChain

LangChain digunakan untuk menghubungkan aplikasi dengan model Gemini.

Bagian yang digunakan:

- `ChatGoogleGenerativeAI`
- `SystemMessage`
- `HumanMessage`
- `llm.invoke()`

Fungsi LangChain di project ini adalah menyusun prompt dan mengirimkannya ke Gemini API.

### 4.2 LangGraph

LangGraph digunakan untuk membuat workflow aplikasi berbentuk graph.

Node utama:

- `classify_intent`
- `safety_check`
- `safety_response`
- `retrieve_context`
- `generate_answer`

Alur graph:

```text
START
  ↓
classify_intent
  ↓
safety_check
  ├── jika red flag → safety_response → END
  └── jika aman → retrieve_context → generate_answer → END
```

### 4.3 LangSmith

LangSmith digunakan untuk tracing dan observability.

Setiap node penting diberi decorator:

```python
@traceable(name="nama_node")
```

Dengan LangSmith, proses berikut dapat dilihat:

- Input user
- Node yang berjalan
- Output setiap node
- Panggilan model Gemini
- Latency proses
- Hasil akhir assistant

---

## 5. Struktur Folder

```text
SkinSense/
│
├── app.py
├── SkinSense_graph.py
├── .env
├── .gitignore
├── requirements.txt
│
├── data/
│   └── knowledge_base.txt
│
├── templates/
│   └── index.html
│
└── static/
    ├── css/
    │   └── style.css
    │
    └── js/
        └── script.js
```

Keterangan:

| File / Folder | Fungsi |
|---|---|
| `app.py` | Server Flask dan endpoint `/api/chat` |
| `SkinSense_graph.py` | Workflow LangGraph, LangChain, Gemini, dan LangSmith |
| `.env` | Menyimpan API key dan konfigurasi project |
| `requirements.txt` | Daftar dependency Python |
| `data/knowledge_base.txt` | Knowledge base skincare sederhana |
| `templates/index.html` | Halaman utama web |
| `static/css/style.css` | Styling tampilan web |
| `static/js/script.js` | Interaksi chat dan request ke backend |

---

## 6. Instalasi di Laptop Baru

### 6.1 Software yang Perlu Diinstall

Sebelum menjalankan project, install terlebih dahulu:

1. Python 3.10 ke atas atau Python 3.12
2. Visual Studio Code
3. Git
4. Browser seperti Google Chrome atau Microsoft Edge
5. Akun Google AI Studio untuk Gemini API Key
6. Akun LangSmith untuk LangSmith API Key

---

### 6.2 Clone atau Ekstrak Project

Jika menggunakan GitHub:

```bash
git clone https://github.com/username/SkinSense.git
cd SkinSense
```

Jika menggunakan ZIP:

1. Ekstrak file ZIP.
2. Buka folder `SkinSense` di VS Code.
3. Buka terminal di folder tersebut.

---

### 6.3 Buat Virtual Environment

Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\activate
```

Jika berhasil, terminal akan menampilkan tanda seperti ini:

```powershell
(.venv) PS C:\Users\...\SkinSense>
```

---

### 6.4 Install Dependency

Jika sudah ada `requirements.txt`:

```powershell
pip install -r requirements.txt
```

Jika belum ada, install manual:

```powershell
pip install flask python-dotenv certifi langchain langchain-core langchain-google-genai langgraph langsmith
```

Lalu simpan dependency:

```powershell
pip freeze > requirements.txt
```

---

## 7. Konfigurasi API Key

Buat file `.env` di folder utama project.

Isi file `.env`:

```env
GOOGLE_API_KEY=isi_api_key_gemini_kamu
GEMINI_MODEL=gemini-2.5-flash

LANGSMITH_API_KEY=isi_api_key_langsmith_kamu
LANGSMITH_TRACING=true
LANGSMITH_PROJECT=SkinSense-UAS-NLP
```

Penting:

- Jangan gunakan tanda kutip pada API key.
- Jangan upload file `.env` ke GitHub.
- Pastikan `.env` masuk ke `.gitignore`.

Contoh `.gitignore`:

```gitignore
.venv/
.env
__pycache__/
*.pyc
```

---

## 🚀 Cara Menjalankan
 
### Prasyarat
- Python 3.10+
- Akun [Google AI Studio](https://aistudio.google.com) untuk Gemini API Key
- Akun [LangSmith](https://smith.langchain.com) untuk tracing
### 1. Clone Repository
```bash
git clone https://github.com/USERNAME/skinsense.git
cd skinsense
```
### ⚠️ Jika menjalankan dari file ZIP/RAR
Hapus folder `.venv/` yang ikut terbawa di dalam folder project terlebih dahulu,
lalu buat virtual environment baru dari awal.
```bash
# Powershell
Remove-Item -Recurse -Force .venv 

### 2. Buat Virtual Environment
```bash
python -m venv .venv
 
# Windows
.\.venv\Scripts\activate
 
# Linux/Mac
source .venv/bin/activate
```
 
### 3. Install Dependencies
```bash
pip install -r requirements.txt
```
 
### 4. Konfigurasi `.env`
Buat file `.env` di folder utama:
```env
GOOGLE_API_KEY=isi_api_key_gemini_kamu
GEMINI_MODEL=gemini-2.5-flash
 
LANGSMITH_API_KEY=isi_api_key_langsmith_kamu
LANGSMITH_TRACING=true
LANGSMITH_PROJECT=SkinSense-UAS-NLP
```
 
### 5. Jalankan Aplikasi
```bash
python app.py
```
Buka browser: `http://127.0.0.1:5000`
 
---
 
## 💬 Cara Penggunaan
 
1. Pilih **jenis kulit** di panel kiri (normal, berminyak, kering, kombinasi, sensitif, acne-prone)
2. Pilih **masalah utama** (jerawat, komedo, kulit kusam, bekas jerawat, dll)
3. Pilih **budget** (hemat, menengah, bebas)
4. Ketik pertanyaan skincare atau pilih **Quick Prompt**
5. Klik **Kirim** dan tunggu jawaban SkinSense
### Contoh Pertanyaan
```
Kulit saya berminyak dan sering jerawatan, skincare apa yang cocok?
Apa bedanya niacinamide dan salicylic acid?
Buatkan rutinitas pagi dan malam untuk kulit kusam dan bekas jerawat.
Kulit saya merah, perih, dan bengkak setelah pakai serum baru.
```
 
---
 
## 📸 Screenshot
 
### Landing Page
![Landing Page](image.png)
 
### Halaman Konsultasi AI
![Konsultasi](image-1.png)
 
---

## 12. Troubleshooting

| Masalah | Solusi |
|---|---|
| `ModuleNotFoundError` | Aktifkan `.venv`, lalu jalankan `pip install -r requirements.txt` |
| API key error | Cek file `.env`, pastikan `GOOGLE_API_KEY` dan `LANGSMITH_API_KEY` benar |
| CSS belum berubah | Refresh browser dengan `CTRL + F5` |
| Server berhenti | Jalankan ulang `python app.py` |
| LangSmith trace tidak muncul | Pastikan `LANGSMITH_TRACING=true` dan API key benar |
| SSL error di Windows | Install atau update `certifi`, `httpx`, `google-genai`, dan `langchain-google-genai` |

Update SSL package:

```powershell
pip install --upgrade certifi httpx google-genai langchain-google-genai
```

Tes SSL:

```powershell
python -c "import ssl, certifi; print(certifi.where()); ssl.create_default_context(cafile=certifi.where()); print('SSL OK')"
```

---

## 13. Catatan Keamanan

SkinSense hanya digunakan untuk edukasi skincare dan screening awal.

SkinSense tidak boleh digunakan sebagai pengganti:

- Dokter kulit
- Diagnosis medis resmi
- Resep obat
- Penanganan kondisi darurat

Jika user mengalami kondisi berikut, sistem menyarankan konsultasi ke dokter kulit:

- Bengkak
- Luka terbuka
- Bernanah
- Melepuh
- Sesak napas
- Ruam menyebar
- Perih berat
- Reaksi alergi berat

---

## 14. Kebutuhan Pengumpulan UAS

Checklist sebelum pengumpulan:

- [ ] Video berdurasi 30-50 menit
- [ ] Video memiliki subtitle
- [ ] Video disimpan di Google Drive
- [ ] Link Google Drive dapat dibuka
- [ ] Source code diupload ke GitHub public
- [ ] README sudah rapi
- [ ] README berisi screenshot
- [ ] README berisi cara menjalankan project
- [ ] LangChain, LangGraph, dan LangSmith dijelaskan di video
- [ ] Trace LangSmith dapat ditampilkan saat demo
- [ ] File `.env` tidak terupload ke GitHub

---

## 15. Kesimpulan

SkinSense adalah project NLP/LLM bertema skincare yang menggabungkan:

- **LangChain** untuk prompt dan pemanggilan model Gemini
- **LangGraph** untuk workflow berbasis node dan conditional routing
- **LangSmith** untuk tracing dan observability
- **Gemini API** sebagai model AI
- **Flask** sebagai backend
- **HTML, CSS, JavaScript** sebagai frontend

Dengan fitur skin profile, routine builder, ingredient guide, safety warning, dan clean skincare UI, SkinSense dapat digunakan sebagai sistem pribadi berbasis NLP/LLM yang sesuai dengan kebutuhan UAS.
