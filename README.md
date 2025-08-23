# OCM AI Co-Pilot

An intelligent Excel analysis system for financial rollforward processes with AI-powered learning capabilities.

## 🚀 Features

### Milestone 1: Headless Cell Marking ✅
- **AI-Powered Analysis**: Automatically identifies and marks Excel cells for rollforward processes
- **Color-Coded System**: GREEN for reference headers, YELLOW for data entry, BLUE for date headers
- **Multi-Worksheet Support**: Processes entire workbooks with multiple sheets
- **REST API**: Complete FastAPI backend with automatic documentation

### Milestone 2: The Button and the Link ✅  
- **React UI**: Modern TypeScript interface for file upload and processing
- **Real-Time Feedback**: Loading states and success/error messaging
- **File Management**: Automatic file naming with timestamps
- **CORS-Enabled**: Seamless communication between UI and API

### Milestone 3: The Learning Loop ✅
- **Vector Database**: ChromaDB integration for storing correction memories
- **AI Learning**: System learns from human corrections to improve accuracy
- **Memory Retrieval**: Past corrections inform future analyses
- **Knowledge APIs**: Endpoints for storing and retrieving learning data

## 🏗️ Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   React UI      │    │   FastAPI       │    │   ChromaDB      │
│   (Port 3000)   │───▶│   (Port 6001)   │───▶│   (Port 8001)   │
│                 │    │                 │    │                 │
│ File Upload     │    │ AI Analysis     │    │ Vector Store    │
│ Progress UI     │    │ Cell Marking    │    │ Learning Loop   │
│ Result Display  │    │ Memory Storage  │    │ Embeddings      │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

## 🛠️ Technology Stack

- **Backend**: FastAPI, Python 3.11, Pydantic
- **Frontend**: React 18, TypeScript, Axios  
- **AI/ML**: OpenAI-compatible LLM integration, sentence-transformers
- **Database**: ChromaDB vector database with persistent storage
- **Infrastructure**: Docker Compose, multi-stage builds
- **File Processing**: openpyxl for Excel manipulation

## 🚦 Quick Start

### Prerequisites
- Docker and Docker Compose
- LM Studio running at `http://192.168.101.70:1234/v1` (configurable)

### Start All Services
```bash
# Start all containers
docker-compose up -d

# Check service status
docker-compose ps

# View logs
docker-compose logs -f co-pilot-api
```

### Access Points
- **UI**: http://localhost:3000
- **API**: http://localhost:6001
- **API Docs**: http://localhost:6001/docs
- **ChromaDB**: http://localhost:8001

## 📊 API Endpoints

### Core Analysis
- `POST /api/v1/actions/mark-file` - Analyze Excel file and create marked version
- `GET /api/v1/health` - Basic health check
- `POST /api/v1/test-connection` - Test LLM connectivity

### Learning Loop
- `POST /api/v1/memory-test` - Test vector database integration
- `POST /api/v1/store-correction` - Store human corrections for learning
- `GET /api/v1/knowledge-health` - Check knowledge base status

## 🧠 Learning Loop Usage

### Store a Correction
```bash
curl -X POST "http://localhost:6001/api/v1/store-correction" \
  -H "Content-Type: application/json" \
  -d '{
    "worksheet_name": "Budget Q1", 
    "ai_action": "Marked G15 YELLOW",
    "human_correction": "Removed marking, G15 is a calculated total"
  }'
```

### Test Integration
```bash
# Run comprehensive test suite
python3 test_learning_loop.py

# Or test individual components
curl -X POST "http://localhost:6001/api/v1/memory-test"
```

## 🎯 How It Works

1. **Upload Excel File**: User uploads file via React UI
2. **AI Analysis**: FastAPI processes file using AI agent
3. **Memory Retrieval**: System fetches relevant past corrections from ChromaDB
4. **Enhanced Analysis**: AI considers previous corrections in decision making
5. **Cell Marking**: Creates new Excel file with color-coded markings
6. **Learning Storage**: Human corrections stored as vector embeddings
7. **Continuous Improvement**: Each correction improves future accuracy

## 🔧 Configuration

### Environment Variables
Create `.env` file:
```bash
# LLM Configuration
LLM_BASE_URL=http://192.168.101.70:1234/v1
LLM_MODEL_NAME=local-model

# Database Configuration
CHROMA_HOST=vector-db
CHROMA_PORT=8000

# API Configuration
API_PORT=6001
UI_PORT=3000
```

### Docker Volumes
- `./data:/home/app/data` - File upload storage
- `./chroma_data:/chroma/.chroma/index` - Vector database persistence
- `./src/app:/home/app/app` - Live code reloading (development)

## 🎨 Cell Marking Rules

The AI follows precise financial analysis rules:

- **🟢 GREEN (92D050)**: Reference headers ("Actual", "Budget")
- **🟡 YELLOW (FFC000)**: Data entry cells (intersection of data rows and reference columns)
- **🔵 BLUE (00B0F0)**: Date headers requiring monthly updates
- **⚪ IGNORED**: Variance columns and calculated fields

## 🏗️ Development

### Local Development
```bash
# Install dependencies
pip install -r requirements.txt

# Start services
docker-compose up -d vector-db  # Database only
uvicorn app.main:app --reload   # API with hot reload

# Frontend development
cd ui
npm start  # React dev server
```

### Testing
```bash
# Test learning loop integration
python3 test_learning_loop.py

# API health checks
curl http://localhost:6001/api/v1/health
curl http://localhost:6001/api/v1/knowledge-health

# Full workflow test
# 1. Upload file via UI at http://localhost:3000
# 2. Check marked file in ./data/marked_files/
# 3. Verify learning loop with memory-test endpoint
```

## 📈 Monitoring

### Health Checks
- **API Health**: `/api/v1/health`
- **LLM Connection**: `/api/v1/test-connection` 
- **Knowledge Base**: `/api/v1/knowledge-health`

### Logs
```bash
# View all logs
docker-compose logs -f

# Specific service logs
docker-compose logs -f co-pilot-api
docker-compose logs -f vector-db
```

## 🔮 Future Enhancements

- **Advanced Embeddings**: Upgrade to fine-tuned financial domain models
- **Batch Processing**: Support for multiple file uploads
- **Analytics Dashboard**: Visualize learning patterns and accuracy improvements
- **User Management**: Role-based access and correction attribution
- **Export Formats**: Support for additional spreadsheet formats

### Milestone 4: The Review UI - "Closing the Loop" ✅
- **Human-AI Collaboration**: Interactive review interface for AI results
- **Correction Submission**: Simple interface for submitting human corrections
- **Learning Integration**: UI corrections automatically stored in AI memory
- **Complete Workflow**: End-to-end intelligent system with human feedback loop

## 🏆 Milestones Completed

- ✅ **Milestone 0**: Project scaffolding and containerization
- ✅ **Milestone 1**: Headless cell marking with AI analysis
- ✅ **Milestone 2**: React UI with file upload and processing
- ✅ **Milestone 3**: Vector database learning loop integration  
- ✅ **Milestone 4**: Human-AI collaboration interface with correction workflow

## 📝 License

This project is part of the OCM AI Co-Pilot development initiative.

---

🤖 **Generated with [Claude Code](https://claude.ai/code)** - AI-powered development assistant