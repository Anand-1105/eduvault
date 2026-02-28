# 🎓 EduVault - AI-Powered Security Questionnaire Automation

[![FastAPI](https://img.shields.io/badge/FastAPI-0.109.0-009688.svg?style=flat&logo=FastAPI&logoColor=white)](https://fastapi.tiangolo.com)
[![React](https://img.shields.io/badge/React-18.2.0-61DAFB.svg?style=flat&logo=React&logoColor=black)](https://reactjs.org)
[![Python](https://img.shields.io/badge/Python-3.11+-3776AB.svg?style=flat&logo=Python&logoColor=white)](https://www.python.org)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-15-336791.svg?style=flat&logo=PostgreSQL&logoColor=white)](https://www.postgresql.org)
[![License](https://img.shields.io/badge/License-Proprietary-red.svg)](LICENSE)

> **Enterprise-grade AI system that automatically answers vendor security questionnaires using Retrieval-Augmented Generation (RAG), reducing response time from days to minutes.**

---

## 📋 Table of Contents

- [Overview](#-overview)
- [Key Features](#-key-features)
- [Architecture](#-architecture)
- [Tech Stack](#-tech-stack)
- [Prerequisites](#-prerequisites)
- [Installation](#-installation)
- [Configuration](#-configuration)
- [Usage Workflow](#-usage-workflow)
- [API Documentation](#-api-documentation)
- [Database Schema](#-database-schema)
- [Testing](#-testing)
- [Performance Metrics](#-performance-metrics)
- [Security](#-security)
- [Deployment](#-deployment)
- [Troubleshooting](#-troubleshooting)

---

## 🎯 Overview

EduVault is a production-ready SaaS platform that leverages Claude 3.5 Sonnet and FAISS vector search to automatically generate accurate, cited answers to vendor security questionnaires. Built for educational institutions and enterprises managing multiple vendor assessments.

### Problem Statement

Organizations spend **40-60 hours per month** manually answering repetitive security questionnaires from vendors. EduVault reduces this to **minutes** while maintaining accuracy and providing full audit trails.

### Solution

- **AI-Powered Answers**: Claude 3.5 Sonnet generates contextual responses
- **Semantic Search**: FAISS indexes reference documents for instant retrieval
- **Human-in-the-Loop**: Review, edit, and approve all AI-generated content
- **Version Control**: Complete audit trail with rollback capabilities
- **Export Ready**: Professional DOCX/PDF reports with citations

---

## ✨ Key Features

### 🤖 AI Answer Generation
- **Claude 3.5 Sonnet** integration for natural language generation
- **Confidence scoring** (0.0-1.0) with detailed explanations
- **Evidence-based responses** with document citations
- **Streaming support** for real-time answer generation

### 📚 Document Management
- **Multi-format support**: PDF and TXT documents
- **Automatic chunking**: 512 tokens per chunk with 50-token overlap
- **Semantic indexing**: OpenAI embeddings + FAISS vector store
- **Version tracking**: Document versioning with labels

### 🔍 Intelligent Retrieval
- **Vector similarity search**: Top-K retrieval (default: 6 chunks)
- **Similarity threshold**: Configurable (default: 0.45)
- **Section-aware**: Preserves document structure and references
- **Multi-document**: Searches across entire knowledge base

### ✏️ Human Review & Editing
- **In-line editing**: Modify AI-generated answers
- **Regeneration**: Re-run AI for specific questions
- **Version history**: Immutable audit trail
- **Restore capability**: Rollback to any previous version

### 📊 Observability & Metrics
- **AI reliability dashboard**: Coverage %, confidence distribution
- **Real-time audit logs**: All actions tracked with timestamps
- **Confidence badges**: Visual indicators (High/Medium/Low)
- **Coverage analysis**: Identifies unanswered questions

### 📤 Export & Reporting
- **DOCX export**: Formatted Word documents with citations
- **PDF export**: Professional reports with cover pages
- **Citation preservation**: All evidence sources included
- **Custom branding**: Organization name and metadata

### 🔐 Security & Multi-tenancy
- **Supabase Auth**: JWT-based authentication
- **Organization isolation**: Row-level security (RLS)
- **Role-based access**: Admin, Reviewer, Viewer roles
- **Audit trail**: Complete activity logging

---

## 🏗️ Architecture

### System Design

```
┌─────────────────────────────────────────────────────────────┐
│                        React Frontend                        │
│  (Vite + TypeScript + Tailwind CSS + React Router)         │
└────────────────────────┬────────────────────────────────────┘
                         │ REST API (JSON)
                         ▼
┌─────────────────────────────────────────────────────────────┐
│                     FastAPI Backend                          │
│  ┌──────────────┬──────────────┬──────────────────────┐    │
│  │   Routers    │   Services   │   Database Models    │    │
│  │  (REST API)  │  (Business)  │   (SQLAlchemy ORM)   │    │
│  └──────────────┴──────────────┴──────────────────────┘    │
└───┬──────────────┬──────────────┬──────────────────────────┘
    │              │              │
    ▼              ▼              ▼
┌─────────┐  ┌──────────┐  ┌────────────────────┐
│Supabase │  │ Claude   │  │  FAISS + OpenAI    │
│Auth + DB│  │ 3.5 API  │  │    Embeddings      │
│         │  │          │  │                    │
│PostgreSQL│  │Anthropic │  │ Vector Similarity  │
└─────────┘  └──────────┘  └────────────────────┘
```

### Data Flow: Answer Generation

```
1. User uploads PDF → Backend parses → Chunks text (512 tokens)
                   ↓
2. OpenAI generates embeddings (1536 dimensions)
                   ↓
3. FAISS indexes vectors for similarity search
                   ↓
4. User creates questionnaire + adds questions
                   ↓
5. Click "Generate" → For each question:
   a. Query FAISS for top 6 relevant chunks (cosine similarity)
   b. Build prompt: question + retrieved chunks + instructions
   c. Call Claude API with JSON mode
   d. Parse response: answer + confidence + evidence IDs
   e. Save to DB: answer + version + evidence_snippets
                   ↓
6. Display answers with citations and confidence scores
```

---

## 🛠️ Tech Stack

### Frontend
- **React 18.2** - UI framework
- **TypeScript** - Type safety
- **Tailwind CSS** - Utility-first styling
- **Vite** - Build tool and dev server
- **React Router** - Client-side routing
- **Axios** - HTTP client

### Backend
- **FastAPI 0.109** - Modern Python web framework
- **Python 3.11+** - Programming language
- **SQLAlchemy 2.0** - ORM with async support
- **Pydantic** - Data validation
- **Uvicorn** - ASGI server
- **Alembic** - Database migrations

### AI & ML
- **Claude 3.5 Sonnet** (Anthropic) - Answer generation
- **OpenAI text-embedding-3-small** - Document embeddings (1536 dims)
- **FAISS** - Vector similarity search (Facebook AI)
- **PyPDF2** - PDF parsing
- **tiktoken** - Token counting

### Database & Storage
- **PostgreSQL 15** - Primary database
- **Supabase** - Auth + managed PostgreSQL
- **Supabase Storage** - Document storage (S3-compatible)

### DevOps
- **Docker** - Containerization
- **Docker Compose** - Local development
- **Git** - Version control

---

## 📦 Prerequisites

### Required Software

| Software | Version | Purpose | Installation |
|----------|---------|---------|--------------|
| **Python** | 3.11+ | Backend runtime | [python.org](https://www.python.org/downloads/) |
| **Node.js** | 18+ | Frontend build | [nodejs.org](https://nodejs.org/) |
| **Docker** | 20+ | Database container | [docker.com](https://www.docker.com/get-started) |
| **Git** | 2.0+ | Version control | [git-scm.com](https://git-scm.com/) |

### Required API Keys

| Service | Purpose | Cost | How to Get |
|---------|---------|------|------------|
| **Anthropic** | Claude 3.5 Sonnet | $0.003/1K tokens | [console.anthropic.com](https://console.anthropic.com/) |
| **OpenAI** | Embeddings | $0.0001/1K tokens | [platform.openai.com](https://platform.openai.com/api-keys) |
| **Supabase** | Auth + Database | Free tier available | [supabase.com](https://supabase.com/) |

### Cost Estimates

**Testing Phase**: ~$1 (100 questions + 10 documents)  
**Production**: ~$5-10/month (1,000 questions + 100 documents)

---

## 🚀 Installation

### 1. Clone Repository

```bash
git clone https://github.com/Anand-1105/eduvault.git
cd eduvault
```

### 2. Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Frontend Setup

```bash
cd frontend

# Install dependencies
npm install
```

### 4. Database Setup

```bash
# Start PostgreSQL with Docker
docker-compose up -d

# Verify database is running
docker ps
```

---

## ⚙️ Configuration

### Environment Variables

Create `backend/.env` file:

```bash
# Application
APP_ENV=development
SECRET_KEY=your-secret-key-change-in-production

# Supabase (Get from: https://supabase.com/dashboard/project/_/settings/api)
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_ANON_KEY=your-anon-key-here
SUPABASE_SERVICE_ROLE_KEY=your-service-role-key-here
SUPABASE_STORAGE_BUCKET=reference-docs

# Database
DATABASE_URL=postgresql+asyncpg://postgres:password@localhost:5432/postgres

# AI APIs
ANTHROPIC_API_KEY=sk-ant-api03-your-key-here
OPENAI_API_KEY=sk-proj-your-key-here

# Vector DB
FAISS_INDEX_PATH=./data/faiss_index
EMBEDDING_MODEL=text-embedding-3-small
EMBEDDING_DIMENSIONS=1536

# Retrieval
RETRIEVAL_TOP_K=6
RETRIEVAL_SIMILARITY_THRESHOLD=0.45

# LLM
CLAUDE_MODEL=claude-3-5-sonnet-20241022
ACTIVE_PROMPT_VERSION=v2.1-json-mode
MAX_TOKENS=2048
```

### Getting API Keys

#### Anthropic (Claude)
1. Visit [console.anthropic.com](https://console.anthropic.com/)
2. Sign up or log in
3. Navigate to **Settings → API Keys**
4. Click **Create Key**
5. Add credits: **Settings → Plans & Billing** (minimum $5)
6. Copy key to `.env`

#### OpenAI (Embeddings)
1. Visit [platform.openai.com/api-keys](https://platform.openai.com/api-keys)
2. Sign up or log in
3. Click **+ Create new secret key**
4. Add billing: **Account → Billing** (minimum $5)
5. Copy key to `.env`

#### Supabase (Auth + Database)
1. Visit [supabase.com](https://supabase.com/)
2. Create new project
3. Go to **Settings → API**
4. Copy **URL**, **anon key**, and **service_role key**
5. Create storage bucket: **Storage → Create bucket** (name: `reference-docs`)

---

## 🎮 Usage Workflow

### Complete User Journey

#### Phase 1: Setup & Authentication

```
1. User visits application
2. Signs up with email/password (Supabase Auth)
3. Organization auto-created on first login
4. User assigned "admin" role
5. Redirected to dashboard
```

#### Phase 2: Document Upload & Indexing

```
1. Navigate to "Documents" tab
2. Click "Upload Document"
3. Select PDF/TXT file (e.g., security-policy.pdf)
4. Choose document type: Policy, Certification, Architecture
5. Add version label (optional): "v3.2, Jan 2026"
6. Click "Upload"

Backend Process:
├─ Upload to Supabase Storage
├─ Parse PDF/TXT → Extract text
├─ Chunk text (512 tokens, 50 overlap)
├─ Generate embeddings via OpenAI
├─ Index vectors in FAISS
├─ Save chunks to PostgreSQL
└─ Update status: "done"

Result: Document searchable in ~2-3 seconds per MB
```

#### Phase 3: Questionnaire Creation

```
1. Navigate to "Questionnaires" tab
2. Click "New Questionnaire"
3. Enter title: "Vendor Security Assessment 2026"
4. Enter vendor name: "Acme Corp"
5. Click "Create"
6. Status: "draft"
```

#### Phase 4: Add Questions

**Option A: Manual Entry**
```
1. Click "Add Question"
2. Enter question #1: "Do you encrypt data at rest?"
3. Select type: "standard"
4. Click "Save"
5. Repeat for all questions
```

**Option B: Bulk Import**
```
1. Click "Import Questions"
2. Paste JSON array:
   [
     {"question_number": 1, "question_text": "...", "question_type": "standard"},
     {"question_number": 2, "question_text": "...", "question_type": "standard"}
   ]
3. Click "Import"
4. All questions added instantly
```

#### Phase 5: AI Answer Generation

```
1. Click "Generate Answers" button
2. Progress indicator shows: "Processing question 1/10..."

For Each Question:
├─ Query FAISS for top 6 relevant chunks
│  └─ Cosine similarity > 0.45 threshold
├─ Build prompt with question + chunks
├─ Call Claude API (JSON mode)
├─ Parse response:
│  ├─ answer_text
│  ├─ is_answered (true/false)
│  ├─ confidence_score (0.0-1.0)
│  ├─ confidence_explanation
│  └─ evidence_chunk_ids
├─ Save answer to database
├─ Create evidence_snippets (links to chunks)
└─ Create version record (v1, "ai_generated")

3. Status updates: "review"
4. Counters updated: answered_count, unanswered_count
5. Results displayed with confidence badges

Timing: ~3-5 seconds per question
```

#### Phase 6: Human Review & Editing

**Review Answers**
```
1. Scroll through generated answers
2. Check confidence badges:
   - 🟢 High (>0.8): Green badge
   - 🟡 Medium (0.5-0.8): Yellow badge
   - 🔴 Low (<0.5): Red badge
   - ⚪ Not Found: Gray badge
3. Read confidence explanations
4. Review evidence citations:
   - Filename
   - Section reference (e.g., "§3.1")
   - Chunk preview
   - Similarity score
```

**Edit Answer**
```
1. Click "Edit" on answer
2. Modify text in editor
3. Click "Save"

Backend Process:
├─ Create new version (v2, "human_edit")
├─ Update answer.human_edited = true
├─ Update answer.current_version_id
└─ Create audit log

Result: "Edited" badge appears
```

**Regenerate Answer**
```
1. Click "Regenerate" on answer
2. Wait for new AI response

Backend Process:
├─ Re-query FAISS (may find new chunks)
├─ Call Claude API again
├─ Delete old evidence_snippets
├─ Create new evidence_snippets
├─ Create new version (v3, "regenerated")
└─ Update answer.human_edited = false

Result: Fresh answer with updated confidence
```

**Restore Previous Version**
```
1. Click "History" on answer
2. View all versions:
   - v1: AI Generated (2026-03-01 10:15)
   - v2: Human Edit (2026-03-01 10:20)
   - v3: Regenerated (2026-03-01 10:25)
3. Click "Restore" on v1
4. Confirm restoration

Backend Process:
├─ Create new version (v4, "restored")
├─ Copy v1 text to current answer
├─ Update answer.human_edited = true
└─ Create audit log

Result: Answer reverted, full history preserved
```

#### Phase 7: Export & Delivery

```
1. Click "Export" button
2. Select format: DOCX or PDF
3. Click "Download"

Backend Process:
├─ Fetch questionnaire + all answers + evidence
├─ Generate document:
│  ├─ Cover page (org name, title, vendor, date)
│  ├─ Questions in order (1, 2, 3...)
│  ├─ Answers below each question
│  ├─ Citations with filenames and sections
│  ├─ Confidence scores
│  └─ Flag unanswered questions (red text)
├─ Create audit log
└─ Return binary file

3. File downloads: "Vendor Security Assessment 2026.docx"
4. Open in Word/LibreOffice
5. Review and send to vendor

Timing: ~1-2 seconds for 50 questions
```

---

## 📡 API Documentation

### Authentication

All endpoints (except `/health`) require JWT authentication.

**Header**:
```
Authorization: Bearer <access_token>
```

### Core Endpoints

#### Health Check
```http
GET /health
```
Response:
```json
{
  "status": "ok",
  "version": "2.0.0",
  "env": "development",
  "claude_model": "claude-3-5-sonnet-20241022",
  "prompt_version": "v2.1-json-mode"
}
```

#### Authentication
```http
GET /auth/me
```
Response:
```json
{
  "user_id": "uuid",
  "email": "user@example.com",
  "role": "admin",
  "org_id": "uuid",
  "org_name": "My Organization"
}
```

#### Document Upload
```http
POST /docs/upload
Content-Type: multipart/form-data

file: <binary>
doc_type: "policy"
version_label: "v3.2, Jan 2026"
```
Response:
```json
{
  "id": "uuid",
  "filename": "security-policy.pdf",
  "doc_type": "policy",
  "chunk_count": 45,
  "embedding_status": "done",
  "created_at": "2026-03-01T10:00:00Z"
}
```

#### Create Questionnaire
```http
POST /questionnaires
Content-Type: application/json

{
  "title": "Vendor Security Assessment 2026",
  "vendor_name": "Acme Corp"
}
```

#### Generate Answers
```http
POST /questionnaires/{id}/generate
```
Response:
```json
{
  "questionnaire_id": "uuid",
  "total": 10,
  "answered": 9,
  "unanswered": 1,
  "errors": []
}
```

#### Export Questionnaire
```http
GET /questionnaires/{id}/export?format=docx
```
Returns: Binary file (DOCX or PDF)

### Full API Documentation

When running locally, visit:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

---

## 🗄️ Database Schema

### Entity Relationship Diagram

```
organizations (multi-tenant root)
  ├── users (Supabase Auth UID)
  ├── questionnaires
  │     └── questions
  │           └── answers
  │                 ├── versions (immutable audit trail)
  │                 └── evidence_snippets
  │                       └── doc_chunks
  └── reference_docs
        └── doc_chunks (embeddings)
```

### Key Tables

**organizations**
- `id` (UUID, PK)
- `name` (String) - e.g., "MIT Alumni Office"
- `slug` (String, Unique) - URL-safe identifier
- `plan` (String) - free | pro | enterprise
- `max_users` (Integer)

**users**
- `id` (UUID, PK) - Matches Supabase Auth UID
- `org_id` (UUID, FK → organizations)
- `email` (String, Unique)
- `role` (String) - admin | reviewer | viewer

**questionnaires**
- `id` (UUID, PK)
- `org_id` (UUID, FK → organizations)
- `title` (String)
- `vendor_name` (String)
- `status` (String) - draft | processing | review | complete
- `total_questions` (Integer)
- `answered_count` (Integer)
- `unanswered_count` (Integer)

**questions**
- `id` (UUID, PK)
- `questionnaire_id` (UUID, FK → questionnaires)
- `question_number` (Integer)
- `question_text` (Text)
- `question_type` (String) - standard | trick | ambiguous

**answers**
- `id` (UUID, PK)
- `question_id` (UUID, FK → questions)
- `answer_text` (Text)
- `is_answered` (Boolean) - false = "Not found"
- `confidence_score` (Float) - 0.0 to 1.0
- `confidence_explanation` (Text)
- `prompt_version` (String)
- `human_edited` (Boolean)
- `current_version_id` (UUID, FK → versions)

**versions** (immutable, append-only)
- `id` (UUID, PK)
- `answer_id` (UUID, FK → answers)
- `version_number` (Integer) - Auto-increments per answer
- `answer_text` (Text)
- `confidence_score` (Float)
- `change_reason` (String) - ai_generated | human_edit | regenerated | restored
- `edited_by` (UUID, FK → users)

**reference_docs**
- `id` (UUID, PK)
- `org_id` (UUID, FK → organizations)
- `filename` (String)
- `storage_path` (String) - Supabase Storage path
- `doc_type` (String) - policy | certification | architecture
- `chunk_count` (Integer)
- `embedding_status` (String) - pending | processing | done | error

**doc_chunks**
- `id` (UUID, PK)
- `doc_id` (UUID, FK → reference_docs)
- `chunk_index` (Integer) - 0-based position
- `section_ref` (String) - e.g., "§3.1"
- `section_title` (String) - e.g., "Encryption at Rest"
- `chunk_text` (Text)
- `embedding_id` (String) - FAISS index ID
- `token_count` (Integer)

**evidence_snippets** (links answers to chunks)
- `id` (UUID, PK)
- `answer_id` (UUID, FK → answers)
- `chunk_id` (UUID, FK → doc_chunks)
- `similarity_score` (Float) - Cosine similarity
- `rank` (Integer) - 1 = most relevant

**audit_logs** (append-only, never delete)
- `id` (UUID, PK)
- `org_id` (UUID, FK → organizations)
- `user_id` (UUID, FK → users)
- `action` (String) - e.g., "answer.generated", "document.deleted"
- `resource_type` (String) - answer | document | questionnaire
- `resource_id` (UUID)
- `meta_data` (JSON) - Additional context
- `created_at` (Timestamp, Immutable)

---

## 🧪 Testing

### Quick Smoke Test (5 minutes)

```bash
# 1. Start services
docker-compose up -d
cd backend && python -m uvicorn app.main:app --reload &
cd frontend && npm run dev &

# 2. Test health endpoint
curl http://localhost:8000/health

# 3. Open browser
open http://localhost:5173

# 4. Test workflow
# - Sign up with test account
# - Upload a PDF document
# - Create questionnaire with 3 questions
# - Generate answers
# - Verify citations appear
```

### Comprehensive Testing

The application includes 24 comprehensive test cases covering:

**Phase-3A: Authentication** (4 tests)
- Signup flow with org creation
- Login with JWT tokens
- Logout and session cleanup
- Token expiration and refresh

**Phase-3B: Document Upload** (5 tests)
- PDF upload and ingestion
- TXT upload and processing
- Invalid file type rejection
- Chunk viewing and verification
- Document deletion with FAISS cleanup

**Phase-3C: Questionnaire Flow** (5 tests)
- Questionnaire creation
- Manual question entry
- Bulk question import
- AI answer generation with citations
- Answer review with confidence badges

**Phase-3D: Editing & Versions** (4 tests)
- Human answer editing
- Single answer regeneration
- Version history viewing
- Previous version restoration

**Phase-3E: Export** (3 tests)
- DOCX export with formatting
- PDF export with citations
- Structure preservation verification

**Phase-3F: Observability** (3 tests)
- AI reliability metrics panel
- Real-time log updates
- Confidence badge display

### Test Execution

```bash
# Backend tests
cd backend
pytest tests/ -v --cov=app

# Frontend tests
cd frontend
npm test

# Integration tests
npm run test:e2e
```

---

## 📊 Performance Metrics

### Benchmarks (Measured on M1 Mac, 16GB RAM)

| Operation | Time | Notes |
|-----------|------|-------|
| Document ingestion | 2-3 sec/MB | PDF parsing + embedding + indexing |
| Answer generation | 3-5 sec/question | FAISS search + Claude API |
| FAISS search | <100ms | 10,000 chunks indexed |
| Export generation | 1-2 sec | 50 questions with citations |
| Database query | <50ms | Typical read operation |

### Scalability

**Current Capacity** (Single instance):
- **Documents**: 1,000+ documents, 50,000+ chunks
- **Questionnaires**: 100+ concurrent questionnaires
- **Users**: 50+ concurrent users
- **Throughput**: 10-20 questions/minute (Claude API limit)

**Production Recommendations**:
- Use Celery for async answer generation
- Implement Redis caching for frequent queries
- Consider Pinecone/Weaviate for >1M chunks
- Add load balancer for >100 concurrent users

### Cost Analysis

**Monthly Costs** (1,000 questions, 100 documents):

| Service | Usage | Cost |
|---------|-------|------|
| Anthropic (Claude) | 200K tokens | ~$5.00 |
| OpenAI (Embeddings) | 1.5M tokens | ~$0.15 |
| Supabase (Free tier) | <500MB DB | $0.00 |
| Total | | **~$5.15/month** |

**Enterprise Scale** (10,000 questions, 1,000 documents):
- Anthropic: ~$50/month
- OpenAI: ~$1.50/month
- Supabase Pro: $25/month
- **Total: ~$76.50/month**

---

## 🔒 Security

### Authentication & Authorization
- **JWT tokens** via Supabase Auth (RS256 algorithm)
- **Token expiration**: 1 hour (auto-refresh)
- **Row-level security** (RLS) in PostgreSQL
- **Organization isolation**: Users can only access their org's data

### API Security
- **CORS** configured for specific origins only
- **Rate limiting**: 10 requests/minute per user (configurable)
- **Input validation**: Pydantic schemas on all endpoints
- **SQL injection protection**: SQLAlchemy ORM (parameterized queries)

### Data Protection
- **Encryption at rest**: PostgreSQL encryption
- **Encryption in transit**: HTTPS/TLS 1.3
- **API key storage**: Environment variables only (never committed)
- **Audit logging**: All actions tracked with user ID and timestamp

### Compliance
- **GDPR ready**: User data deletion support
- **SOC 2 compatible**: Audit trail and access controls
- **Data residency**: Configurable (Supabase regions)

---

## 🚢 Deployment

### Production Checklist

- [ ] Set `APP_ENV=production` in `.env`
- [ ] Generate strong `SECRET_KEY` (32+ characters)
- [ ] Configure production database URL
- [ ] Set up Supabase production project
- [ ] Add production API keys (Anthropic, OpenAI)
- [ ] Configure CORS for production domain
- [ ] Set up SSL/TLS certificates
- [ ] Configure backup strategy
- [ ] Set up monitoring (Sentry, DataDog)
- [ ] Configure log aggregation
- [ ] Set up CI/CD pipeline
- [ ] Load test with expected traffic

### Docker Deployment

```bash
# Build images
docker-compose -f docker-compose.prod.yml build

# Start services
docker-compose -f docker-compose.prod.yml up -d

# View logs
docker-compose logs -f backend
```

### Cloud Deployment Options

**Recommended Stack**:
- **Frontend**: Vercel, Netlify, or AWS Amplify
- **Backend**: AWS ECS, Google Cloud Run, or Railway
- **Database**: Supabase (managed) or AWS RDS
- **Vector Store**: Pinecone or Weaviate (for scale)

---

## 🐛 Troubleshooting

### Common Issues

#### "API key failed" or "Credit balance too low"

**Solution**:
1. Verify API keys in `.env` file
2. Check credit balance:
   - Anthropic: https://console.anthropic.com/settings/plans
   - OpenAI: https://platform.openai.com/account/billing
3. Add credits ($5 minimum each)
4. Wait 1-2 minutes for activation
5. Restart backend server

#### "Connection refused" to database

**Solution**:
```bash
# Stop and restart Docker
docker-compose down
docker-compose up -d

# Wait 10 seconds for PostgreSQL to start
sleep 10

# Restart backend
cd backend
python -m uvicorn app.main:app --reload
```

#### "FAISS index not found" or search errors

**Solution**:
```bash
# Remove corrupted index
rm -rf backend/data/faiss_index

# Re-upload documents to rebuild index
# Documents will be re-indexed automatically
```

#### "Module not found" errors

**Solution**:
```bash
cd backend
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

#### Frontend won't start

**Solution**:
```bash
cd frontend
rm -rf node_modules package-lock.json
npm install
npm run dev
```

### Debug Mode

Enable detailed logging:

```bash
# Backend
export LOG_LEVEL=DEBUG
python -m uvicorn app.main:app --reload --log-level debug

# Frontend
npm run dev -- --debug
```

---

## 📞 Support & Contact

### Documentation
- **API Docs**: http://localhost:8000/docs (when running)
- **Architecture**: See [Architecture](#-architecture) section
- **Database Schema**: See [Database Schema](#-database-schema) section

### External Resources
- **Anthropic Docs**: https://docs.anthropic.com/
- **OpenAI Docs**: https://platform.openai.com/docs/
- **FastAPI Docs**: https://fastapi.tiangolo.com/
- **Supabase Docs**: https://supabase.com/docs

### Issues & Contributions
- **GitHub Issues**: https://github.com/Anand-1105/eduvault/issues
- **Pull Requests**: Welcome! Please follow coding standards

---

## 📄 License

Proprietary - All rights reserved

---

## 🙏 Acknowledgments

- **Anthropic** for Claude 3.5 Sonnet API
- **OpenAI** for embedding models
- **Facebook AI** for FAISS vector search
- **Supabase** for auth and database infrastructure

---

## 🎓 For Interviewers

### Key Technical Highlights

1. **Production-Ready Architecture**
   - Async/await throughout (FastAPI + SQLAlchemy)
   - Proper error handling and validation
   - Comprehensive audit logging
   - Version control for all AI outputs

2. **AI/ML Integration**
   - RAG implementation with FAISS
   - Confidence scoring and explainability
   - Human-in-the-loop workflow
   - Evidence-based citations

3. **Database Design**
   - Normalized schema with proper relationships
   - Immutable audit trail (versions, logs)
   - Multi-tenant with organization isolation
   - Efficient indexing for performance

4. **Security Best Practices**
   - JWT authentication with Supabase
   - Row-level security (RLS)
   - Input validation with Pydantic
   - SQL injection protection via ORM

5. **Code Quality**
   - Type hints throughout (Python + TypeScript)
   - Modular architecture (routers, services, models)
   - Comprehensive error handling
   - RESTful API design

### Testing the Application

**Quick Demo Path** (10 minutes):
1. Sign up → Creates org automatically
2. Upload `sample-policy.pdf` → See chunking in action
3. Create questionnaire → Add 5 questions
4. Generate answers → See AI + citations
5. Edit answer → See version control
6. Export DOCX → See professional output

**Advanced Features to Explore**:
- Regenerate single answer (shows FAISS re-query)
- Restore previous version (shows audit trail)
- View confidence explanations (shows AI reasoning)
- Check audit logs (shows complete activity history)

### Questions I Can Answer

- Architecture decisions and trade-offs
- Scaling strategies for production
- AI prompt engineering approach
- Database schema design rationale
- Security implementation details
- Performance optimization techniques
- Testing strategy and coverage
- Deployment and DevOps practices

---

**Built with ❤️ using Claude 3.5 Sonnet, FastAPI, and React**

*Last Updated: March 1, 2026*
