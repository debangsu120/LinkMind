# LinkMind AI - LinkedIn Post Generator

AI-powered LinkedIn post generator with **React frontend**, **FastAPI backend**, and **llama.cpp (C++)** for LLM inference. Optimized for 8GB RAM / No GPU systems.

---

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                        Frontend (React)                     │
│                    http://localhost:5173                     │
└─────────────────────────────┬───────────────────────────────┘
                              │ API Calls
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                      Backend (FastAPI)                      │
│                    http://localhost:8000                    │
│                                                              │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐       │
│  │   LinkedIn   │  │  llama.cpp   │  │  Database    │       │
│  │     API      │  │   (C++)      │  │   (SQLite)   │       │
│  └──────────────┘  └──────────────┘  └──────────────┘       │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
                    ┌─────────────────┐
                    │    Models       │
                    │ (GGUF files)    │
                    │  - Gemma 3B     │
                    │  - TinyLama     │
                    └─────────────────┘
```

---

## System Requirements

| Component | Requirement |
|-----------|-------------|
| **RAM** | 8GB minimum |
| **Storage** | ~4GB for models |
| **GPU** | Not required (CPU inference) |
| **Python** | 3.10+ |
| **Node.js** | 18+ |

---

## Installation

### Step 1: Clone/Setup Project

```bash
# Create project structure
mkdir LinkMind_Ai
cd LinkMind_Ai
```

### Step 2: Install Backend

```bash
cd backend
pip install -r requirements.txt
```

### Step 3: Install Frontend

```bash
cd frontend
npm install
```

---

## Running the Application

### Terminal 1 - Backend (FastAPI)

```bash
cd backend
python main.py
```

Backend runs at: `http://localhost:8000`

### Terminal 2 - Frontend (React + Vite)

```bash
cd frontend
npm run dev
```

Frontend runs at: `http://localhost:5173`

---

## Models (llama.cpp C++)

### Primary Model: Gemma 3B IT (Q4_K_M)
- **Size:** ~2.5GB
- **Purpose:** Main post generation
- **Quantization:** Q4_K_M (optimized for CPU)
- **Download:** Auto-downloads on first run

### Callback Model: TinyLlama 1.1B (Q4_K_M)
- **Size:** ~700MB
- **Purpose:** Quick validations/summaries
- **Quantization:** Q4_K_M

Both models use **llama.cpp** C++ inference engine via `llama-cpp-python`.

---

## LinkedIn API Setup

### 1. Create LinkedIn Developer App
1. Go to [LinkedIn Developer Console](https://www.linkedin.com/developers/apps)
2. Create new app
3. App Name: `LinkMind AI`

### 2. Configure OAuth
- **Redirect URL:** `http://localhost:5173/callback`
- **Scopes:** `r_liteprofile`, `r_emailaddress`, `w_member_social`

### 3. Get Credentials
- Note your **Client ID** and **Client Secret**
- Enter in the app sidebar

### 4. Authorize
- Click the authorization link
- Paste the code from URL
- Connected!

---

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/generate` | POST | Generate LinkedIn post |
| `/api/history` | GET | Get post history |
| `/api/stats` | GET | Get generation stats |
| `/api/linkedin/credentials` | POST | Save LinkedIn credentials |
| `/api/linkedin/auth/url` | GET | Get OAuth URL |
| `/api/linkedin/auth/callback` | POST | Complete OAuth |
| `/api/linkedin/post` | POST | Post to LinkedIn |
| `/api/linkedin/status` | GET | Check auth status |
| `/api/models/status` | GET | Model loading status |

---

## Project Structure

```
LinkMind_Ai/
├── backend/
│   ├── main.py           # FastAPI app
│   ├── config.py        # Configuration
│   ├── llm_engine.py    # llama.cpp (C++) integration
│   ├── linkedin_client.py # LinkedIn API
│   ├── database.py      # SQLite storage
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── App.jsx      # Main React component
│   │   ├── main.jsx    # React entry
│   │   └── index.css   # Styles
│   ├── package.json
│   └── vite.config.js
├── models/              # GGUF model files
├── data/                # Database & credentials
└── README.md
```

---

## Usage

1. **Open browser** - Go to `http://localhost:5173`
2. **Enter topic** - What do you want to post about?
3. **Select style** - Professional, Casual, Inspiring, Educational
4. **Generate** - Click "Generate Post"
   - Gemma 3B creates the post (llama.cpp C++)
   - TinyLama validates (callback)
5. **Review** - Edit if needed
6. **Post** - Click "Post to LinkedIn"

---

## Memory Optimization (8GB RAM)

If you experience memory issues, edit `backend/config.py`:

```python
N_CTX = 1024  # Reduce context window (default: 2048)
```

---

## Troubleshooting

### Model Download Fails
Manually download from HuggingFace:
- [Gemma 3B GGUF](https://huggingface.co/bartowski/gemma-3b-it-GGUF)
- [TinyLlama GGUF](https://huggingface.co/TheBloke/TinyLlama-1.1B-Chat-v1.0-GGUF)

Place `.gguf` files in `models/` folder.

### Out of Memory
- Reduce `N_CTX` in config.py
- Close other applications
- Use smaller model quantization

### LinkedIn Auth Issues
- Verify redirect URL matches exactly
- Check app has correct scopes

---

## Notes

- **First run:** Models download automatically (~3GB total)
- **Offline:** Post generation works offline after models downloaded
- **Security:** Credentials encrypted with Fernet
- **Storage:** Local SQLite database, no cloud