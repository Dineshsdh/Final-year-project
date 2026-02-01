# FusionSeek - Offline Multimodal RAG System

An offline Retrieval-Augmented Generation (RAG) system with Indic NLP support and Voice Intelligence.

## Project Structure

```
Project/
├── backend/           # FastAPI Backend (Python)
│   ├── main.py       # Entry point
│   ├── routes/       # API routes
│   ├── config.py     # Configuration
│   └── ...
├── frontend-react/    # React Frontend (Vite)
│   ├── src/
│   │   ├── components/  # React components
│   │   ├── hooks/       # Custom React hooks
│   │   ├── api/         # API service layer
│   │   └── App.jsx      # Main app component
│   └── ...
└── frontend/          # (Legacy) Vanilla JS Frontend
```

## Running the Application

### Prerequisites

- Python 3.9+
- Node.js 18+
- Ollama (for LLM)

### 1. Start Ollama Service

Make sure Ollama is running with the required model:

```bash
ollama serve
# In another terminal:
ollama pull llama2
```

### 2. Start Backend (Port 8000)

```bash
cd backend
pip install -r requirements.txt
python main.py
```

The backend API will be available at:
- API: http://localhost:8000
- Documentation: http://localhost:8000/docs

### 3. Start Frontend (Port 3000)

```bash
cd frontend-react
npm install
npm run dev
```

The frontend will be available at:
- http://localhost:3000

## Features

- 📄 **Document Processing**: Upload and process PDF, DOCX, TXT, and image files
- 🔍 **Semantic Search**: FAISS-based vector similarity search
- 🤖 **RAG with Ollama**: Local LLM for intelligent responses
- 🌏 **Indic Language Support**: Process documents in Indian languages
- 🎤 **Voice Queries**: Whisper-based speech-to-text
- 🔊 **Text-to-Speech**: Voice responses for accessibility

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/health/` | GET | Health check and system status |
| `/documents/list` | GET | List all documents |
| `/documents/upload` | POST | Upload a document |
| `/documents/process` | POST | Process a document |
| `/documents/{id}` | DELETE | Delete a document |
| `/query/` | POST | Send a text query |
| `/voice/query` | POST | Send a voice query |

## Development

### Frontend Development

The React frontend uses Vite for fast development with hot module replacement.

```bash
cd frontend-react
npm run dev
```

### Backend Development

The FastAPI backend runs with auto-reload enabled.

```bash
cd backend
python main.py
```

## Environment Variables

### Frontend (.env)
```
VITE_API_URL=http://localhost:8000
```

### Backend (.env)
```
OLLAMA_MODEL=llama2
OLLAMA_BASE_URL=http://localhost:11434
```
