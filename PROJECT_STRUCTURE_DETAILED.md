# Detailed Project Structure - HelpDeskPro RAG System

## 📁 Complete File Organization

```
helpdeskpro-rag-system/
├── README.md                           # Project overview and setup instructions
├── PROJECT_STRUCTURE.md               # This file - folder organization and module purposes
├── WORKFLOW_DESIGN.md                 # State machine diagrams and database schema
├── API-SPECIFICATION.yml              # OpenAPI 3.0 specification
├── POSTMAN_COLLECTION.json            # Postman collection for API testing
├── docker-compose.yml                 # Single compose file for all services
├── CHAT_HISTORY.md                    # Design journey and AI assistant collaboration
├── .env.example                       # Environment variables template
├── .gitignore                         # Git ignore rules
├── pyproject.toml                     # Python project configuration
├── requirements.txt                   # Python dependencies
├── coverage-report.html               # Test coverage report
├── coverage-report.xml                # XML coverage report for CI/CD
│
├── backend/                           # Python FastAPI Backend
│   ├── Dockerfile                     # Backend container configuration
│   ├── requirements.txt               # Backend dependencies
│   ├── pyproject.toml                 # Backend project config
│   ├── alembic.ini                    # Database migration configuration
│   │
│   ├── app/                          # Main application package
│   │   ├── __init__.py
│   │   ├── main.py                   # FastAPI application entry point
│   │   ├── config.py                 # Configuration management
│   │   ├── database.py               # Database connection setup
│   │   │
│   │   ├── core/                     # Core application components
│   │   │   ├── __init__.py
│   │   │   ├── security.py           # JWT authentication & authorization
│   │   │   ├── dependencies.py       # FastAPI dependency injection
│   │   │   ├── exceptions.py         # Custom exception classes
│   │   │   └── middleware.py         # Custom middleware
│   │   │
│   │   ├── api/                      # API layer
│   │   │   ├── __init__.py
│   │   │   ├── v1/                   # API version 1
│   │   │   │   ├── __init__.py
│   │   │   │   ├── auth.py           # Authentication endpoints
│   │   │   │   ├── documents.py      # Document management endpoints
│   │   │   │   ├── conversations.py  # Chat & conversation endpoints
│   │   │   │   ├── feedback.py       # Feedback collection endpoints
│   │   │   │   ├── search.py         # Search endpoints
│   │   │   │   └── admin.py          # Admin endpoints
│   │   │   └── websocket/            # WebSocket endpoints
│   │   │       ├── __init__.py
│   │   │       └── chat.py           # Real-time chat WebSocket
│   │   │
│   │   ├── models/                   # Data models
│   │   │   ├── __init__.py
│   │   │   ├── database.py           # SQLAlchemy database models
│   │   │   ├── schemas.py            # Pydantic request/response schemas
│   │   │   └── vector.py             # Vector database models
│   │   │
│   │   ├── services/                 # Business logic layer
│   │   │   ├── __init__.py
│   │   │   ├── rag_service.py        # RAG engine implementation
│   │   │   ├── embedding_service.py  # Embedding generation service
│   │   │   ├── conversation_service.py # Conversation management
│   │   │   ├── feedback_service.py   # Feedback processing
│   │   │   ├── document_service.py   # Document processing
│   │   │   ├── evaluation_service.py # RAG evaluation
│   │   │   └── external_api_service.py # Third-party integrations
│   │   │
│   │   ├── workers/                  # Background job workers
│   │   │   ├── __init__.py
│   │   │   ├── celery.py             # Celery configuration
│   │   │   ├── document_processor.py # Document processing jobs
│   │   │   ├── embedding_worker.py   # Embedding generation jobs
│   │   │   └── escalation_worker.py  # Escalation processing jobs
│   │   │
│   │   ├── utils/                    # Utility functions
│   │   │   ├── __init__.py
│   │   │   ├── file_parser.py        # Document parsing utilities
│   │   │   ├── chunking.py           # Text chunking strategies
│   │   │   ├── external_apis.py      # Third-party API clients
│   │   │   ├── validators.py         # Input validation utilities
│   │   │   └── helpers.py            # General helper functions
│   │   │
│   │   └── migrations/               # Database migrations
│   │       ├── versions/
│   │       │   ├── 001_initial_migration.py
│   │       │   ├── 002_add_feedback_table.py
│   │       │   └── 003_add_escalation_table.py
│   │       └── env.py
│   │
│   └── tests/                        # Backend tests
│       ├── __init__.py
│       ├── conftest.py              # Test configuration and fixtures
│       ├── test_api/                # API endpoint tests
│       │   ├── __init__.py
│       │   ├── test_auth.py
│       │   ├── test_documents.py
│       │   ├── test_conversations.py
│       │   ├── test_feedback.py
│       │   └── test_search.py
│       ├── test_services/            # Service layer tests
│       │   ├── __init__.py
│       │   ├── test_rag_service.py
│       │   ├── test_embedding_service.py
│       │   ├── test_conversation_service.py
│       │   └── test_feedback_service.py
│       ├── test_workers/             # Background job tests
│       │   ├── __init__.py
│       │   ├── test_document_processor.py
│       │   └── test_embedding_worker.py
│       ├── test_utils/               # Utility function tests
│       │   ├── __init__.py
│       │   ├── test_file_parser.py
│       │   └── test_chunking.py
│       └── test_data/                # Test data files
│           ├── sample_documents/
│           │   ├── test.pdf
│           │   ├── test.docx
│           │   └── test.md
│           └── fixtures/
│               ├── users.json
│               └── documents.json
│
├── ui/                               # Streamlit UI Demo
│   ├── Dockerfile                    # UI container configuration
│   ├── requirements.txt              # UI dependencies
│   ├── app.py                        # Main Streamlit application
│   │
│   ├── pages/                        # UI pages
│   │   ├── __init__.py
│   │   ├── document_upload.py        # Document upload interface
│   │   ├── chat_interface.py         # Chat interface
│   │   ├── feedback_panel.py         # Feedback collection
│   │   └── admin_dashboard.py        # Admin interface
│   │
│   ├── components/                   # Reusable UI components
│   │   ├── __init__.py
│   │   ├── chat_widget.py            # Chat component
│   │   ├── document_viewer.py        # Document display
│   │   ├── feedback_widget.py        # Feedback collection
│   │   └── file_uploader.py          # File upload component
│   │
│   ├── utils/                        # UI utilities
│   │   ├── __init__.py
│   │   ├── api_client.py             # Backend API client
│   │   ├── state_management.py       # Session state management
│   │   └── helpers.py                # UI helper functions
│   │
│   └── assets/                       # Static assets
│       ├── images/
│       │   ├── logo.png
│       │   └── icons/
│       └── styles/
│           └── custom.css
│
├── docs/                             # Additional documentation
│   ├── api/                          # API documentation
│   │   ├── endpoints.md
│   │   └── examples.md
│   ├── deployment/                   # Deployment guides
│   │   ├── docker.md
│   │   ├── production.md
│   │   └── troubleshooting.md
│   └── development/                  # Development guides
│       ├── setup.md
│       ├── testing.md
│       └── contributing.md
│
├── scripts/                          # Utility scripts
│   ├── setup.sh                      # Environment setup script
│   ├── test.sh                       # Test execution script
│   ├── deploy.sh                     # Deployment script
│   └── data/                         # Data management scripts
│       ├── seed_database.py
│       └── migrate_data.py
│
└── monitoring/                       # Monitoring and logging
    ├── prometheus/
    │   └── prometheus.yml
    ├── grafana/
    │   └── dashboards/
    └── logs/
        ├── app.log
        └── worker.log
```

---

## 📋 Module Descriptions

### Backend Modules

#### Core Application (`app/`)
- **main.py**: FastAPI application initialization, middleware setup, route registration
- **config.py**: Environment variable management, application settings
- **database.py**: Database connection setup, session management

#### Core Components (`app/core/`)
- **security.py**: JWT token generation/validation, password hashing, RBAC
- **dependencies.py**: FastAPI dependency injection for auth, database, etc.
- **exceptions.py**: Custom exception classes for error handling
- **middleware.py**: Custom middleware for logging, CORS, rate limiting

#### API Layer (`app/api/`)
- **v1/auth.py**: User authentication, login/logout, token refresh
- **v1/documents.py**: Document upload, list, delete, status checking
- **v1/conversations.py**: Chat management, message sending, history retrieval
- **v1/feedback.py**: Feedback submission, analytics, escalation triggers
- **v1/search.py**: Semantic search, hybrid search, search filters
- **v1/admin.py**: System management, user management, configuration
- **websocket/chat.py**: Real-time chat communication

#### Data Models (`app/models/`)
- **database.py**: SQLAlchemy ORM models for PostgreSQL
- **schemas.py**: Pydantic models for request/response validation
- **vector.py**: Qdrant vector database models and operations

#### Business Logic (`app/services/`)
- **rag_service.py**: RAG pipeline implementation, document retrieval, response generation
- **embedding_service.py**: Text embedding generation using OpenAI/other models
- **conversation_service.py**: Conversation context management, thread handling
- **feedback_service.py**: Feedback processing, analytics, escalation logic
- **document_service.py**: Document parsing, chunking, preprocessing
- **evaluation_service.py**: RAG evaluation metrics, A/B testing
- **external_api_service.py**: Third-party API integrations (enterprise search, escalation)

#### Background Workers (`app/workers/`)
- **celery.py**: Celery configuration, task routing, worker setup
- **document_processor.py**: Document processing background jobs
- **embedding_worker.py**: Embedding generation background jobs
- **escalation_worker.py**: Escalation processing background jobs

#### Utilities (`app/utils/`)
- **file_parser.py**: Document parsing for PDF, DOCX, Markdown
- **chunking.py**: Text chunking strategies (fixed-size, semantic, hierarchical)
- **external_apis.py**: HTTP clients for third-party services
- **validators.py**: Input validation, file type checking
- **helpers.py**: General utility functions, data transformations

### UI Modules

#### Main Application (`ui/`)
- **app.py**: Streamlit application entry point, navigation, session state

#### Pages (`ui/pages/`)
- **document_upload.py**: File upload interface, progress tracking
- **chat_interface.py**: Chat UI, message display, real-time updates
- **feedback_panel.py**: Feedback collection, rating interface
- **admin_dashboard.py**: System metrics, user management, configuration

#### Components (`ui/components/`)
- **chat_widget.py**: Reusable chat component with message history
- **document_viewer.py**: Document display, source highlighting
- **feedback_widget.py**: Rating interface, comment collection
- **file_uploader.py**: Drag-and-drop file upload component

#### Utilities (`ui/utils/`)
- **api_client.py**: HTTP client for backend API communication
- **state_management.py**: Streamlit session state management
- **helpers.py**: UI helper functions, data formatting

### Testing Modules

#### Test Configuration (`tests/`)
- **conftest.py**: Pytest configuration, fixtures, test database setup
- **test_api/**: API endpoint testing with various scenarios
- **test_services/**: Business logic testing, service layer validation
- **test_workers/**: Background job testing, task execution validation
- **test_utils/**: Utility function testing, edge case validation
- **test_data/**: Test fixtures, sample documents, mock data

---

## 🔧 Configuration Files

### Python Configuration
- **pyproject.toml**: Project metadata, build configuration, tool settings
- **requirements.txt**: Python package dependencies
- **alembic.ini**: Database migration configuration

### Docker Configuration
- **Dockerfile**: Container build instructions
- **docker-compose.yml**: Multi-service orchestration
- **.dockerignore**: Files to exclude from Docker build

### Environment Configuration
- **.env.example**: Environment variables template
- **.env**: Local environment variables (not committed)
- **.gitignore**: Git ignore rules

### Testing Configuration
- **pytest.ini**: Pytest configuration
- **coverage.ini**: Coverage reporting configuration

---

## 📊 Key Design Patterns

### 1. Layered Architecture
- **API Layer**: FastAPI endpoints and request/response handling
- **Service Layer**: Business logic and domain operations
- **Data Layer**: Database models and data access
- **Utility Layer**: Helper functions and external integrations

### 2. Dependency Injection
- FastAPI's dependency system for database sessions, authentication
- Service layer dependency injection for testability
- Configuration management through environment variables

### 3. Repository Pattern
- Data access abstraction through service classes
- Separation of database operations from business logic
- Easy testing with mock repositories

### 4. Factory Pattern
- Service factory for creating instances with dependencies
- Configuration factory for different environments
- Test factory for creating test data

### 5. Observer Pattern
- Event-driven architecture for background jobs
- WebSocket event handling for real-time updates
- Celery task routing and execution

---

## 🚀 Development Workflow

### 1. Local Development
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

### 2. Testing
```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=app --cov-report=html

# Run specific test categories
pytest tests/test_api/
pytest tests/test_services/
```

### 3. Docker Development
```bash
# Start all services
docker-compose up

# Start specific services
docker-compose up postgres qdrant redis

# Run tests in container
docker-compose exec backend pytest
```

### 4. Database Management
```bash
# Create migration
alembic revision --autogenerate -m "Description"

# Apply migrations
alembic upgrade head

# Rollback migration
alembic downgrade -1
```

---

## 📈 Monitoring and Observability

### 1. Logging
- Structured logging with correlation IDs
- Different log levels for different environments
- Centralized log aggregation

### 2. Metrics
- Application performance metrics
- Business metrics (queries, feedback, escalations)
- Infrastructure metrics (CPU, memory, disk)

### 3. Health Checks
- API health endpoints
- Database connectivity checks
- External service availability checks

### 4. Error Tracking
- Exception logging and tracking
- Error rate monitoring
- Alerting for critical errors

This detailed project structure ensures maintainability, scalability, and clear separation of concerns while providing comprehensive documentation for all components.



