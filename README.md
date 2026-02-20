# HelpDeskPro RAG System

A RAG-powered knowledge management system for support agents that enables intelligent document search, conversational AI, and feedback-driven learning.

## 🚀 Features

- **Document Management**: Upload and process PDF, DOCX, and Markdown documents
- **Semantic Search**: Intelligent document retrieval using Qdrant vector database
- **Conversational AI**: Context-aware chat interface with source citations
- **Feedback System**: Simple HELPFUL/NOT_HELPFUL feedback with expert escalation
- **Background Processing**: Asynchronous document processing and embedding generation
- **Real-time Chat**: WebSocket support for live conversations
- **Admin Dashboard**: System monitoring and management interface

## 🏗️ Architecture

- **Backend**: Python FastAPI with SQLAlchemy ORM
- **Vector Database**: Qdrant for semantic search
- **Database**: PostgreSQL for metadata storage
- **Cache & Queue**: Redis for caching and background jobs
- **UI**: Streamlit for simple, intuitive interface
- **Background Jobs**: Celery for asynchronous processing

## 📋 Prerequisites

- Docker and Docker Compose
- Python 3.10+ (for local development)
- OpenAI API key

## 🚀 Quick Start

### 1. Clone the Repository

```bash
git clone <repository-url>
cd helpdeskpro-rag-system
```

### 2. Environment Setup

```bash
# Copy environment variables
cp env.example .env

# Edit .env file with your OpenAI API key
nano .env
```

### 3. Start All Services

```bash
# Start all services with Docker Compose
docker-compose up -d

# Check service status
docker-compose ps
```

### 4. Access the Application

- **API Documentation**: http://localhost:8000/docs
- **Streamlit UI**: http://localhost:8501
- **Flower (Celery Monitoring)**: http://localhost:5555

## 🔧 Configuration

### Environment Variables

Key environment variables in `.env`:

```env
# OpenAI Configuration
OPENAI_API_KEY=your-openai-api-key-here
OPENAI_MODEL=gpt-4
EMBEDDING_MODEL=text-embedding-ada-002

# Database
DATABASE_URL=postgresql://admin:password@postgres:5432/helpdeskpro

# Vector Database
QDRANT_URL=http://qdrant:6333
QDRANT_COLLECTION=documents

# Redis
REDIS_URL=redis://redis:6379

# Security
SECRET_KEY=your-secret-key-change-in-production
```

### Service Configuration

- **PostgreSQL**: Port 5432, Database: `helpdeskpro`
- **Qdrant**: Port 6333, Collection: `documents`
- **Redis**: Port 6379
- **Backend API**: Port 8000
- **Streamlit UI**: Port 8501

## 📚 Usage

### 1. Upload Documents

1. Open the Streamlit UI at http://localhost:8501
2. Navigate to "Document Upload"
3. Upload PDF, DOCX, or Markdown files
4. Documents are automatically processed and indexed

### 2. Chat with Documents

1. Go to "Chat Interface"
2. Ask questions about your uploaded documents
3. Get intelligent responses with source citations
4. Continue conversations with context preservation

### 3. Provide Feedback

1. Use "Feedback Panel" to rate responses
2. Rate as HELPFUL or NOT_HELPFUL
3. Add optional comments
4. NOT_HELPFUL feedback triggers expert escalation

### 4. Monitor System

1. Check "Admin Dashboard" for system metrics
2. Monitor document processing status
3. View conversation history and feedback analytics

## 🧪 Testing

### Run Tests

```bash
# Run all tests
cd backend
pytest

# Run with coverage
pytest --cov=app --cov-report=html

# Run specific test categories
pytest tests/test_api/
pytest tests/test_services/
```

### Test Coverage

- Target: 90%+ coverage for critical components
- Reports: HTML and XML coverage reports generated
- Location: `backend/coverage-report.html`

## 🔄 Development

### Local Development Setup

```bash
# Backend development
cd backend
python -m venv venv
source venv/bin/activate  # or venv\Scripts\activate on Windows
pip install -r requirements.txt
uvicorn app.main:app --reload

# UI development
cd ui
streamlit run app.py

# Background workers
celery -A app.workers.celery worker --loglevel=info
```

### Database Migrations

```bash
# Create migration
alembic revision --autogenerate -m "Description"

# Apply migrations
alembic upgrade head

# Rollback migration
alembic downgrade -1
```

## 📊 API Documentation

### Authentication

```bash
# Login
curl -X POST "http://localhost:8000/api/v1/auth/login" \
  -H "Content-Type: application/json" \
  -d '{"email": "agent@helpdeskpro.com", "password": "password"}'
```

### Document Management

```bash
# Upload document
curl -X POST "http://localhost:8000/api/v1/documents/upload" \
  -H "Authorization: Bearer <token>" \
  -F "file=@document.pdf" \
  -F "title=User Manual"

# List documents
curl -X GET "http://localhost:8000/api/v1/documents" \
  -H "Authorization: Bearer <token>"
```

### Chat Interface

```bash
# Send message
curl -X POST "http://localhost:8000/api/v1/conversations/chat" \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{"message": "How do I reset my password?"}'
```

Complete API documentation available at http://localhost:8000/docs

## 🐳 Docker Services

### Service Overview

- **postgres**: PostgreSQL database
- **qdrant**: Vector database for embeddings
- **redis**: Cache and message queue
- **backend**: FastAPI application
- **worker**: Celery background workers
- **ui**: Streamlit user interface
- **flower**: Celery monitoring dashboard

### Service Management

```bash
# Start specific services
docker-compose up postgres qdrant redis

# View logs
docker-compose logs backend
docker-compose logs worker

# Restart service
docker-compose restart backend

# Scale workers
docker-compose up --scale worker=3
```

## 🔍 Monitoring

### Health Checks

- **API Health**: http://localhost:8000/health
- **Service Status**: `docker-compose ps`
- **Celery Monitoring**: http://localhost:5555

### Logs

```bash
# View all logs
docker-compose logs -f

# View specific service logs
docker-compose logs -f backend
docker-compose logs -f worker
```

## 🚨 Troubleshooting

### Common Issues

1. **Database Connection Error**
   - Ensure PostgreSQL is running: `docker-compose ps postgres`
   - Check database URL in `.env`

2. **Qdrant Connection Error**
   - Verify Qdrant is running: `docker-compose ps qdrant`
   - Check Qdrant URL configuration

3. **OpenAI API Error**
   - Verify API key is set in `.env`
   - Check API key validity and usage limits

4. **Worker Not Processing**
   - Check Redis connection: `docker-compose ps redis`
   - Verify worker status: `docker-compose logs worker`

### Debug Mode

Enable debug mode for detailed logging:

```env
DEBUG=true
LOG_LEVEL=DEBUG
```

## 📈 Performance

### Optimization Tips

1. **Vector Database**: Use appropriate chunk sizes and overlap
2. **Caching**: Enable Redis caching for frequent queries
3. **Background Jobs**: Scale workers based on processing load
4. **Database**: Use connection pooling and proper indexing

### Monitoring Metrics

- Response time: < 2 seconds for 95% of requests
- Throughput: 100+ concurrent users
- Uptime: 99.9% availability
- Accuracy: 90%+ relevant results in top-5

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Ensure all tests pass
6. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

For support and questions:

- Create an issue in the repository
- Check the troubleshooting section
- Review the API documentation
- Contact the development team

---

**HelpDeskPro RAG System** - Empowering support agents with intelligent knowledge management.



