# OCM AI Co-Pilot - Claude Code Development Context

## 🎯 Project Overview

**OCM AI Co-Pilot** is an enterprise-grade intelligent Excel analysis system for financial rollforward processes. The system combines AI analysis with continuous learning capabilities through human-AI collaboration.

### Mission Statement
Build an intelligent system that automatically identifies and marks Excel cells for financial analysis while continuously learning from human corrections to improve accuracy over time.

---

## 🏆 Current Status (August 23, 2025)

**Version**: 4.0.0 - Production Ready  
**All Milestones**: ✅ COMPLETE  
**Repository**: https://github.com/hdevex/ocm-ai-copilot  
**Latest Commit**: `e9d4293` - Enterprise documentation complete  

### System State
- ✅ **All Services Operational** - Docker Compose deployment running
- ✅ **Learning Loop Active** - AI retrieving and learning from corrections
- ✅ **UI Functional** - Complete human-AI collaboration workflow
- ✅ **Documentation Complete** - Enterprise-level specifications ready

---

## 🏗️ Architecture Quick Reference

### Service Architecture
```
React UI (3000) ←→ FastAPI (6001) ←→ ChromaDB (8001)
                           ↓
                    LM Studio (1234)
```

### Key Components
1. **CellMarkingAgent** (`src/app/services/agent.py`) - RAG-enhanced AI analysis engine
2. **KnowledgeBaseService** (`src/app/services/knowledge_service.py`) - Vector database integration
3. **ReviewCard** (`ui/src/ReviewCard.tsx`) - Human correction interface
4. **API Endpoints** (`src/app/api/endpoints.py`) - RESTful backend services

### Data Flow (The Learning Loop)
1. User uploads Excel file → React UI
2. AI retrieves past corrections → ChromaDB vector search
3. Enhanced analysis → RAG-informed cell marking  
4. Human review → Correction submission via UI
5. Vector storage → Future learning enhancement

---

## 📋 Development Environment Setup

### Prerequisites
```bash
# Required Services
- Docker Desktop with WSL2 backend
- LM Studio at http://192.168.101.70:1234/v1
- 8GB+ RAM, 5GB+ disk space
```

### Quick Start Commands
```bash
# Start all services
docker-compose up -d

# Check service status  
docker-compose ps

# View logs
docker-compose logs co-pilot-api
docker-compose logs vector-db

# Access points
# UI: http://localhost:3000
# API: http://localhost:6001  
# API Docs: http://localhost:6001/docs
# ChromaDB: http://localhost:8001
```

### Development Workflow
```bash
# Code changes (backend)
docker-compose restart co-pilot-api

# Code changes (frontend)  
docker-compose restart co-pilot-ui

# Database reset (if needed)
docker-compose down && docker-compose up -d
```

---

## 🎯 Core Functionality Reference

### AI Cell Marking Rules
- **GREEN (#92D050)**: Reference headers ("Actual", "Budget")
- **YELLOW (#FFC000)**: Data entry cells (intersection of data rows + reference columns)
- **BLUE (#00B0F0)**: Date headers ("MARCH 2025" patterns)
- **IGNORED**: Variance columns, calculated fields

### Key API Endpoints
```bash
# Health Check
GET /api/v1/health

# File Analysis (triggers RAG workflow)
POST /api/v1/actions/mark-file
{
  "file_path": "/home/app/data/source_files/report.xlsx"
}

# Store Human Corrections (feeds learning loop)
POST /api/v1/corrections  
{
  "worksheet_name": "Sheet1",
  "ai_action": "Marked G15 YELLOW", 
  "human_correction": "Removed marking, G15 is calculated"
}

# Knowledge Base Health
GET /api/v1/knowledge-health
```

### Learning Loop Verification
```bash
# 1. Submit correction via API or UI
# 2. Process file again  
# 3. Check logs for: "Found X relevant memories"
docker-compose logs co-pilot-api | grep -i "Found.*memories"
```

---

## 🧠 Technical Implementation Details

### RAG Pattern Implementation
```python
# In agent.py run() method:
# 1. Retrieve relevant memories
relevant_memories = knowledge_service.retrieve_relevant_memories(worksheet_name=name)

# 2. Enhanced prompt construction  
prompt = self._get_analysis_prompt(structure_text, name, relevant_memories)

# 3. LLM analysis with context
llm_result = await llm_client.get_completion(prompt)
```

### Vector Database Integration
```python
# Memory storage format
{
    "document": "For worksheet 'Sheet1', AI suggested: 'X'. Human corrected: 'Y'.",
    "metadata": {
        "worksheet_name": "Sheet1",
        "ai_action": "Marked G15 YELLOW",
        "human_correction": "Removed marking, calculated field"
    }
}
```

### Custom Embedding System
- **Fallback Strategy**: Custom hash-based embeddings when ML models unavailable
- **128-dimensional vectors**: Normalized for similarity search
- **Production Ready**: Handles model download failures gracefully

---

## 🏆 Milestone History & Key Decisions

### Milestone 0: Foundation (Completed Aug 22, 2025)
**Key Deliverables**: Docker infrastructure, FastAPI backend, LM Studio integration
**Technical Decisions**:
- FastAPI chosen for async capabilities and auto-documentation
- Docker Compose for service orchestration
- openpyxl for Excel manipulation

### Milestone 1: Headless Analysis (Completed Aug 22, 2025)  
**Key Deliverables**: AI cell marking, Excel processing, color-coded system
**Technical Decisions**:
- Structured prompts with JSON output for reliability
- Multi-worksheet support with error handling
- File naming with timestamps for uniqueness

### Milestone 2: UI Integration (Completed Aug 22, 2025)
**Key Deliverables**: React TypeScript UI, file upload, real-time feedback
**Technical Decisions**:  
- React with TypeScript for type safety
- Axios for HTTP client
- CORS configuration for UI-API communication
- Port 3000 for UI (avoiding port conflicts)

### Milestone 3: Learning Loop (Completed Aug 22, 2025)
**Key Deliverables**: ChromaDB integration, vector storage, RAG implementation
**Technical Decisions**:
- ChromaDB for vector database (latest version for API v2)
- sentence-transformers for embeddings with custom fallback
- RAG pattern: retrieve → enhance → generate
- Health monitoring with retry logic

### Milestone 4: Human-AI Collaboration (Completed Aug 23, 2025)
**Key Deliverables**: ReviewCard component, correction workflow, complete learning loop
**Technical Decisions**:
- ReviewCard component for intuitive feedback interface
- /corrections endpoint with proper validation
- End-to-end learning verification: UI → API → Vector DB → RAG

---

## 🔧 Common Issues & Solutions

### ChromaDB Connection Issues
```bash
# Symptoms: 503 errors, knowledge-health fails
# Solutions:
docker-compose restart vector-db
docker-compose exec co-pilot-api curl http://vector-db:8000/api/v2/version
```

### LM Studio Connection Issues  
```bash
# Symptoms: File processing fails, LLM timeouts
# Solutions:
curl http://192.168.101.70:1234/v1/models
# Update LLM_BASE_URL in configuration if needed
```

### Memory Embedding Issues
```bash
# Symptoms: Memory storage fails with onnxruntime errors
# Solution: Custom embedding fallback is implemented
# Check: KnowledgeBaseService._simple_embedding() method
```

### UI Build Issues
```bash
# Symptoms: UI changes not reflected
# Solutions:
docker-compose restart co-pilot-ui
# Or full rebuild: docker-compose up --build co-pilot-ui
```

---

## 📚 Key Files & Locations

### Backend Core Files
```
src/app/services/agent.py          # AI analysis engine with RAG
src/app/services/knowledge_service.py  # Vector database integration  
src/app/services/marker.py         # Excel file manipulation
src/app/api/endpoints.py          # REST API endpoints
src/app/models.py                 # Pydantic data models
```

### Frontend Core Files
```
ui/src/App.tsx                   # Main application component
ui/src/ReviewCard.tsx            # Human review interface
ui/src/apiClient.ts              # API communication layer
```

### Configuration & Infrastructure
```
docker-compose.yml               # Service orchestration
Dockerfile                      # Backend container
requirements.txt               # Python dependencies
ui/package.json               # Node.js dependencies
```

### Documentation & Testing
```
README.md                      # Project overview
docs/ENTERPRISE_DOCUMENTATION.md  # Complete technical specs
PROJECT_STATUS.md             # Current status summary
tests/test_learning_loop.py  # Integration testing
```

---

## 🎯 Development Commands Reference

### Git Workflow
```bash
# Check status
git status
git log --oneline -10

# Development workflow  
git checkout -b feature/new-feature
git add -A
git commit -m "feat: implement new feature"
git push origin feature/new-feature

# Production commits
git commit -m "$(cat <<'EOF'
feat: implement feature X

Technical details:
• Key change 1
• Key change 2
• Key change 3

🤖 Generated with [Claude Code](https://claude.ai/code)
Co-Authored-By: Claude <noreply@anthropic.com>
EOF
)"
```

### Docker Management
```bash
# Service management
docker-compose up -d           # Start all services
docker-compose down           # Stop all services
docker-compose restart <service>  # Restart specific service
docker-compose ps            # Check service status
docker-compose logs <service> # View logs

# Development rebuilds
docker-compose up --build    # Rebuild and start
docker-compose build <service>  # Rebuild specific service
```

### Testing & Verification
```bash
# API health checks
curl http://localhost:6001/api/v1/health
curl http://localhost:6001/api/v1/knowledge-health

# Learning loop test
python3 tests/test_learning_loop.py

# Manual correction test
curl -X POST "http://localhost:6001/api/v1/corrections" \
  -H "Content-Type: application/json" \
  -d '{"worksheet_name": "Test", "ai_action": "Marked G15 YELLOW", "human_correction": "Removed, calculated field"}'
```

---

## 🚀 Next Session Startup Checklist

When starting a new Claude Code session:

### 1. Environment Verification
```bash
cd /mnt/c/users/nvntr/documents/ocm_one_ai
git status
docker-compose ps
```

### 2. Service Health Check
```bash
curl http://localhost:6001/api/v1/health
curl http://localhost:6001/api/v1/knowledge-health  
curl -I http://localhost:3000
```

### 3. Learning Loop Verification
```bash
# Quick test to verify RAG is working
curl -X POST "http://localhost:6001/api/v1/actions/mark-file" \
  -H "Content-Type: application/json" \
  -d '{"file_path": "/home/app/data/source_files/march_report.xlsx"}'

# Check for memory retrieval log
docker-compose logs co-pilot-api | grep -i "Found.*memories"
```

### 4. Development Context
- **Current Phase**: Production-ready system, ready for Stage 2 enhancements  
- **Architecture**: Microservices with RAG-enhanced AI and vector learning
- **Team Role**: Continuing development on established, working system
- **Priority**: Maintain stability while adding new capabilities

---

## 🔮 Future Development Context

### Immediate Next Steps
The system is production-ready and waiting for Stage 2 requirements from Kim. Key areas for enhancement:

1. **Advanced Features**: Additional AI capabilities, workflow improvements
2. **Scalability**: Multi-user support, performance optimization  
3. **Enterprise Integration**: SSO, advanced security, audit systems
4. **Analytics**: Learning pattern visualization, accuracy metrics

### Architecture Evolution
- Current foundation supports advanced features
- Vector database can scale to millions of corrections
- RAG pattern enables sophisticated AI enhancement
- Microservices architecture allows independent scaling

### Development Philosophy  
- **Maintain Learning Loop**: Core intelligence system is operational
- **Preserve Data**: Never break existing correction storage
- **Extend, Don't Replace**: Build on proven foundation
- **Enterprise Standards**: Maintain production-ready quality

---

## 📞 Emergency Procedures

### System Recovery
```bash
# Full system restart
docker-compose down && docker-compose up -d

# Database reset (CAUTION: loses learning data)
docker-compose down
sudo rm -rf chroma_data/*
docker-compose up -d

# Service-specific recovery
docker-compose restart co-pilot-api    # Backend issues
docker-compose restart vector-db       # Database issues  
docker-compose restart co-pilot-ui     # Frontend issues
```

### Data Backup
```bash
# Backup vector database
docker-compose exec vector-db tar -czf /tmp/chroma_backup.tar.gz /chroma/.chroma/index
docker cp <container_id>:/tmp/chroma_backup.tar.gz ./chroma_backup_$(date +%Y%m%d).tar.gz

# Backup processed files
tar -czf data_backup_$(date +%Y%m%d).tar.gz data/
```

---

## 🎯 Success Indicators

When system is working correctly, you should see:

### 1. All Services Running
```bash
docker-compose ps
# All services should show "Up" status
```

### 2. Learning Loop Active  
```bash
docker-compose logs co-pilot-api | grep -i "Found.*memories"
# Should show memory retrieval during file processing
```

### 3. UI Operational
- http://localhost:3000 loads ReviewCard interface
- File processing completes successfully  
- Correction submission works without errors

### 4. API Healthy
```bash
curl http://localhost:6001/api/v1/health
# Returns: {"status":"ok"}

curl http://localhost:6001/api/v1/knowledge-health  
# Returns: {"chromadb_connection":"healthy",...}
```

---

**This document serves as the complete development context for the OCM AI Co-Pilot. Any new developer can use this as a comprehensive guide to understand the system architecture, continue development, and maintain the intelligent learning capabilities.**

**Last Updated**: August 23, 2025  
**System Status**: Production Ready - Stage 2 Development Ready  
**Repository**: https://github.com/hdevex/ocm-ai-copilot  

---

*🤖 Generated with [Claude Code](https://claude.ai/code) for seamless development continuity*