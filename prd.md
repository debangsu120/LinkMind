# LinkedMind AI - LinkedIn Post Generator

## Project Overview

**Project Name:** LinkMind AI  
**Type:** AI-Powered LinkedIn Post Generator  
**Architecture:** React + FastAPI + llama.cpp (C++)

---

## Technical Stack

| Layer | Technology |
|-------|------------|
| Frontend | React 18 + Vite |
| Backend | FastAPI (Python) |
| LLM Engine | llama.cpp (C++ via llama-cpp-python) |
| Database | SQLite |
| Models | Gemma 3B IT (Q4_K_M) + TinyLlama 1.1B (Q4_K_M) |

---

## System Requirements

- **RAM:** 8GB (optimized for CPU inference)
- **GPU:** Not required (CPU-only via llama.cpp)
- **Storage:** ~4GB for models

---

## Model Configuration

| Model | Size | Purpose | Engine |
|-------|------|---------|--------|
| **Gemma 3B IT Q4_K_M** | ~2.5GB | Main post generation | llama.cpp (C++) |
| **TinyLlama 1.1B Q4_K_M** | ~700MB | Callback/validation | llama.cpp (C++) |

---

## API Endpoints

### Generation
- `POST /api/generate` - Generate LinkedIn post
- `GET /api/models/status` - Check model status

### LinkedIn
- `POST /api/linkedin/credentials` - Save credentials
- `GET /api/linkedin/auth/url` - Get OAuth URL
- `POST /api/linkedin/auth/callback` - Complete auth
- `POST /api/linkedin/post` - Publish post
- `GET /api/linkedin/status` - Check auth status

### History
- `GET /api/history` - Get post history
- `GET /api/stats` - Get stats

---

## UI/UX Specification

### Layout
- **Sidebar:** Settings, LinkedIn credentials, model status, history
- **Main Area:** Post generation and publishing

### Visual Design
- **Theme:** Professional dark mode
- **Primary Color:** #0A66C2 (LinkedIn blue)
- **Secondary Color:** #1E1E1E (dark background)
- **Accent Color:** #70B5F9 (highlight)
- **Font:** Inter, sans-serif

---

## Acceptance Criteria

- [x] React frontend with FastAPI backend
- [x] llama.cpp (C++) for LLM inference
- [x] Runs on 8GB RAM without GPU
- [x] Gemma 3B quantized loads and generates posts
- [x] TinyLama available as callback
- [x] Post generation completes in <60 seconds
- [x] LinkedIn OAuth works
- [x] Can post to LinkedIn successfully
- [x] Clean, professional UI
- [x] History saved locally in SQLite