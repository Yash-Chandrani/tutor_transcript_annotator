# Tutor Transcript Annotator

A weekend-sized project that applies LLM analysis and annotation methods to tutoring data, featuring a web UI, data storage, and a reproducible pipeline using **Ollama** (open-source LLM).

## 🚀 Features

- **Transcript Upload**: Upload CSV or plain text tutoring transcripts
- **LLM Annotation**: Automatically tag tutor utterances with instructional moves using Ollama
- **Strict JSON Schema**: Enforced output format with confidence scores and rationales
- **Web Dashboard**: Streamlit UI for browsing, searching, and analyzing transcripts
- **REST API**: FastAPI backend for programmatic access
- **Database Storage**: SQLite database with SQLAlchemy ORM
- **Analytics**: Basic analytics on annotation distribution and confidence

## 🏗️ Architecture

- **Backend**: FastAPI with SQLAlchemy ORM
- **Database**: SQLite (easily upgradeable to PostgreSQL)
- **LLM**: Ollama (local open-source models)
- **Frontend**: Streamlit dashboard
- **Data Processing**: Pandas for CSV parsing
- **Validation**: Pydantic schemas

## 📋 Prerequisites

- Python 3.8+
- Ollama (for local LLM inference)
- Git

## 🛠️ Installation

### 1. Clone the Repository

```bash
git clone <repository-url>
cd tutor_transcript_annotator
```

### 2. Set Up Python Environment

```bash
# Create virtual environment
python -m venv .venv

# Activate virtual environment
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Install and Set Up Ollama

#### Windows:
1. Download from [https://ollama.ai/download](https://ollama.ai/download)
2. Or use: `winget install Ollama.Ollama`
3. Start Ollama from Start Menu or run `ollama serve`

#### macOS/Linux:
```bash
curl -fsSL https://ollama.ai/install.sh | sh
ollama serve
```

### 4. Pull a Model

```bash
# Pull the default model (3B parameters)
ollama pull llama3.2:3b

# Or try a smaller model for faster inference
ollama pull llama3.2:1b
```

### 5. Test Ollama Setup

```bash
python test_ollama_setup.py
```

This will verify that Ollama is running and the model is available.

## ⚙️ Configuration

Create a `.env` file in the project root:

```env
# Ollama Configuration
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3.2:3b

# Database
DATABASE_URL=sqlite:///./tutor_annotator.db

# Application Settings
DEBUG=true
LOG_LEVEL=INFO

# API Settings
API_HOST=localhost
API_PORT=8000

# Streamlit Settings
STREAMLIT_SERVER_PORT=8501
STREAMLIT_SERVER_ADDRESS=localhost
```

## 🚀 Running the Application

### Option 1: Using Makefile (Recommended)

```bash
# Start both API and UI
make dev

# Or start them separately
make api
make ui
```

### Option 2: Manual Start

#### Terminal 1: Start FastAPI Backend
```bash
python -m uvicorn src.app:app --reload --host localhost --port 8000
```

#### Terminal 2: Start Streamlit UI
```bash
python -m streamlit run ui/app.py --server.port 8501 --server.address localhost
```

### Access the Application

- **API Documentation**: http://localhost:8000/docs
- **Streamlit UI**: http://localhost:8501
- **API Health Check**: http://localhost:8000/health

## 📊 Usage

### 1. Upload Transcripts

1. Navigate to http://localhost:8501
2. Click "Upload Transcript"
3. Upload a CSV file with columns: `session_id`, `turn_id`, `speaker`, `text`
4. Example format:
   ```csv
   session_id,turn_id,speaker,text
   S1,1,TUTOR,"Hello! How are you doing with the math problem?"
   S1,2,STUDENT,"I'm stuck on this fraction problem."
   S1,3,TUTOR,"Let's break it down step by step. What do you see?"
   ```

### 2. Annotate Transcripts

1. Go to "Browse Transcripts"
2. Select a session
3. Click "Annotate Session" to trigger LLM annotation
4. View results in the transcript view

### 3. View Analytics

- Session-level analytics show annotation distribution
- Confidence scores and label frequencies
- Interactive charts using Plotly

## 🔧 API Endpoints

### Core Endpoints

- `GET /health` - Health check
- `GET /transcripts/` - List all sessions
- `GET /transcripts/{session_id}` - Get session details
- `POST /upload/` - Upload transcript file
- `POST /annotate/{session_id}` - Trigger annotation
- `GET /analytics/session/{session_id}` - Session analytics

### Example API Usage

```bash
# Upload a transcript
curl -X POST "http://localhost:8000/upload/" \
  -H "accept: application/json" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@transcript.csv"

# Annotate a session
curl -X POST "http://localhost:8000/annotate/S1" \
  -H "accept: application/json"

# Get session analytics
curl -X GET "http://localhost:8000/analytics/session/S1" \
  -H "accept: application/json"
```

## 🏷️ Annotation Labels

The system uses the following instructional move labels:

- **HINT**: Providing a clue or suggestion without giving the answer
- **PROMPT**: Asking the student to respond or continue
- **EXPLAIN**: Providing explanation or clarification
- **CHECK_FOR_UNDERSTANDING**: Verifying if the student comprehends
- **FEEDBACK_POSITIVE**: Positive reinforcement or praise
- **FEEDBACK_CORRECTIVE**: Correcting errors or misconceptions
- **METACOGNITIVE_PROMPT**: Encouraging reflection on thinking process
- **QUESTION_SCAFFOLDING**: Breaking down complex questions into simpler parts
- **ERROR_DIAGNOSIS**: Identifying and analyzing student errors

## 🧪 Testing

```bash
# Run all tests
pytest

# Run specific test file
pytest tests/test_annotator.py

# Run with coverage
pytest --cov=src
```

## 🐳 Docker Support

```bash
# Build Docker image
make docker-build

# Run with Docker
make docker-run
```

## 📁 Project Structure

```
tutor_transcript_annotator/
├── src/
│   ├── app.py                 # FastAPI application
│   ├── config.py              # Configuration settings
│   ├── models.py              # SQLAlchemy models
│   ├── crud.py                # Database operations
│   ├── schemas.py             # Pydantic schemas
│   ├── routes/                # API routes
│   ├── services/              # Business logic
│   └── utils/                 # Utilities
├── ui/
│   └── app.py                 # Streamlit UI
├── data/
│   └── seeds/                 # Sample data
├── tests/                     # Test files
├── requirements.txt           # Python dependencies
├── Makefile                   # Build commands
├── Dockerfile                 # Docker configuration
└── README.md                  # This file
```

## 🔍 Troubleshooting

### Common Issues

1. **Ollama Connection Error**
   - Ensure Ollama is running: `ollama serve`
   - Check if model is pulled: `ollama list`
   - Test connection: `python test_ollama_setup.py`

2. **Port Already in Use**
   - Change ports in `.env` file
   - Or kill existing processes: `lsof -ti:8000 | xargs kill`

3. **Database Issues**
   - Reset database: `make db-reset`
   - Check migrations: `alembic upgrade head`

4. **Import Errors**
   - Ensure virtual environment is activated
   - Reinstall dependencies: `pip install -r requirements.txt`

### Performance Tips

- Use smaller models (1B instead of 3B) for faster inference
- Adjust batch size in `src/config.py`
- Consider using GPU acceleration with Ollama

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- Built for CMU's PLUS / NTO work
- Uses Ollama for local LLM inference
- Inspired by educational research on tutoring dialogues
