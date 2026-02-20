# System Architecture - HelpDeskPro RAG System

## 1. High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        Frontend Layer                          │
├─────────────────────────────────────────────────────────────────┤
│  Agent UI (React/Vue)  │  Admin UI (React/Vue)  │  Demo UI (Gradio) │
└─────────────────────────────────────────────────────────────────┘
                                │
                                ▼
┌─────────────────────────────────────────────────────────────────┐
│                        API Gateway Layer                       │
├─────────────────────────────────────────────────────────────────┤
│  FastAPI Application  │  WebSocket Server  │  Authentication    │
│  - REST Endpoints     │  - Real-time Chat  │  - JWT/OAuth       │
│  - Rate Limiting      │  - Connection Mgmt │  - RBAC            │
│  - Request Validation │  - Message Queue   │  - Audit Logging   │
└─────────────────────────────────────────────────────────────────┘
                                │
                                ▼
┌─────────────────────────────────────────────────────────────────┐
│                      Business Logic Layer                      │
├─────────────────────────────────────────────────────────────────┤
│  RAG Engine          │  Conversation Mgmt │  Feedback System   │
│  - Query Processing  │  - Context Storage │  - Rating Collection│
│  - Document Retrieval│  - Thread Mgmt     │  - Analytics       │
│  - Response Gen      │  - History Search  │  - Learning Loop    │
└─────────────────────────────────────────────────────────────────┘
                                │
                                ▼
┌─────────────────────────────────────────────────────────────────┐
│                      Data Processing Layer                     │
├─────────────────────────────────────────────────────────────────┤
│  Document Processor  │  Embedding Service │  Background Jobs   │
│  - Text Extraction   │  - Model Inference │  - Celery Workers  │
│  - Chunking          │  - Vector Storage  │  - Job Scheduling  │
│  - Preprocessing     │  - Similarity Search│  - Error Handling  │
└─────────────────────────────────────────────────────────────────┘
                                │
                                ▼
┌─────────────────────────────────────────────────────────────────┐
│                        Data Storage Layer                      │
├─────────────────────────────────────────────────────────────────┤
│  PostgreSQL          │  Vector DB (FAISS) │  Redis Cache       │
│  - Metadata Storage  │  - Embeddings      │  - Session Storage │
│  - User Management   │  - Similarity Index│  - Query Cache     │
│  - Conversation Data │  - Document Chunks │  - Rate Limiting   │
└─────────────────────────────────────────────────────────────────┘
                                │
                                ▼
┌─────────────────────────────────────────────────────────────────┐
│                      External Services Layer                   │
├─────────────────────────────────────────────────────────────────┤
│  LLM APIs            │  File Storage      │  Monitoring        │
│  - OpenAI/Anthropic  │  - S3/MinIO        │  - Prometheus      │
│  - Local Models      │  - Document Store  │  - Grafana         │
│  - Model Switching   │  - Backup/Archive  │  - Alerting        │
└─────────────────────────────────────────────────────────────────┘
```

## 2. Component Specifications

### 2.1 Frontend Components

#### Agent UI (React/Vue.js)
- **Chat Interface**: Real-time conversation with message history
- **Document Viewer**: Display retrieved documents and sources
- **Feedback Panel**: Rate responses and provide detailed feedback
- **File Upload**: Drag-and-drop document ingestion
- **Search Interface**: Advanced query options and filters

#### Admin UI (React/Vue.js)
- **Dashboard**: System metrics, user activity, performance stats
- **Document Management**: Upload, organize, and manage knowledge base
- **User Management**: Agent accounts, roles, and permissions
- **System Configuration**: Model settings, chunking parameters
- **Job Monitoring**: Background job status and logs

#### Demo UI (Gradio/Streamlit)
- **Quick Demo**: Simple chat interface for testing
- **Model Comparison**: Side-by-side model performance
- **Parameter Tuning**: Interactive configuration testing
- **Document Testing**: Upload and query test documents

### 2.2 Backend Services

#### FastAPI Application
```python
# Core application structure
app/
├── api/
│   ├── v1/
│   │   ├── auth.py          # Authentication endpoints
│   │   ├── documents.py     # Document management
│   │   ├── conversations.py # Chat and conversation
│   │   ├── feedback.py      # Feedback collection
│   │   └── admin.py         # Admin operations
│   └── websocket/
│       └── chat.py          # Real-time chat
├── core/
│   ├── config.py           # Configuration management
│   ├── security.py         # Authentication & authorization
│   └── database.py         # Database connections
├── services/
│   ├── rag_service.py      # RAG engine implementation
│   ├── embedding_service.py # Embedding generation
│   ├── conversation_service.py # Context management
│   └── feedback_service.py # Feedback processing
├── models/
│   ├── database.py         # SQLAlchemy models
│   ├── schemas.py          # Pydantic schemas
│   └── vector.py           # Vector database models
└── workers/
    ├── document_processor.py # Document processing jobs
    ├── embedding_worker.py   # Embedding generation jobs
    └── cleanup_worker.py     # Maintenance jobs
```

#### RAG Engine
- **Query Processor**: Natural language understanding and intent classification
- **Retriever**: Vector similarity search with hybrid search capabilities
- **Generator**: LLM integration for response generation
- **Reranker**: Response quality scoring and ranking
- **Context Manager**: Conversation history and context preservation

#### Document Processing Pipeline
- **Parser**: Multi-format document parsing (PDF, DOCX, Markdown)
- **Chunker**: Intelligent text chunking with overlap
- **Preprocessor**: Text cleaning and normalization
- **Embedder**: Vector embedding generation
- **Indexer**: Qdrant vector database indexing and storage

#### RAG Evaluation System
- **Evaluation Framework**: Open-source RAG evaluation tools (RAGAS, LangChain Evaluators)
- **Metrics Collection**: Retrieval accuracy, response quality, user satisfaction
- **A/B Testing**: Compare different RAG configurations
- **Performance Monitoring**: Track evaluation metrics over time
- **Reporting**: Generate evaluation reports and dashboards

### 2.3 Data Models

#### Core Entities
```python
# Database Models (SQLAlchemy)
class Document(Base):
    id: UUID
    file_name: str
    content: str
    file_path: str
    file_type: str  # PDF, DOCX, Markdown
    metadata: JSON  # upload_time, owner
    created_at: datetime
    updated_at: datetime
    status: DocumentStatus

class Conversation(Base):
    id: UUID
    agent_id: UUID
    title: str
    context: JSON
    created_at: datetime
    updated_at: datetime
    is_active: bool

class Message(Base):
    id: UUID
    conversation_id: UUID
    role: MessageRole  # user, assistant, system
    content: str
    metadata: JSON
    created_at: datetime

class Feedback(Base):
    id: UUID
    conversation_id: UUID
    response_id: UUID
    rating: str  # HELPFUL or NOT_HELPFUL
    query: str
    sources: JSON
    ai_response: str
    created_at: datetime

class Escalation(Base):
    id: UUID
    feedback_id: UUID
    query: str
    status: str  # pending, in_progress, resolved
    expert_notes: str
    created_at: datetime

# Vector Models
class DocumentChunk:
    id: str
    document_id: str
    content: str
    embedding: List[float]
    metadata: Dict[str, Any]
    chunk_index: int
```

### 2.4 External Integrations

#### LLM Providers
- **OpenAI API**: GPT-4, GPT-3.5-turbo for response generation
- **Anthropic Claude**: Alternative LLM provider
- **Local Models**: Ollama, Hugging Face Transformers
- **Model Switching**: Dynamic provider selection based on performance

#### Vector Databases
- **Qdrant**: Primary vector storage with advanced filtering and payload support
- **FAISS**: Alternative vector database for development and testing
- **Chroma**: Lightweight option for local development

#### Storage Solutions
- **PostgreSQL**: Primary database for metadata and structured data
- **Redis**: Caching, session storage, and job queue
- **S3/MinIO**: Document storage and backup
- **Elasticsearch**: Optional full-text search capabilities

#### Third-Party Integrations
- **Enterprise Search Service**: Fallback search API when RAG retrieval fails
- **Expert Escalation Service**: Mock external API for handling NOT_HELPFUL feedback
- **External API Management**: Configurable endpoints, timeouts, and retry logic
- **Integration Monitoring**: Logging and monitoring of external service calls

## 3. Data Flow Architecture

### 3.1 Document Ingestion Flow
```
Document Upload → Validation → Parsing → Chunking → 
Embedding Generation → Vector Storage → Index Update → 
Metadata Storage → Notification
```

### 3.2 Query Processing Flow
```
User Query → Authentication → Query Processing → 
Vector Search → Document Retrieval → Reranking → 
LLM Generation → Response Formatting → 
Context Update → Response Delivery
```

### 3.3 Feedback Processing Flow
```
Feedback Submission → Validation → Storage → 
Rating Check → If NOT_HELPFUL → Escalation Service → 
Expert Queue → If HELPFUL → Analytics Processing → 
Performance Metrics → Reporting
```

## 4. Security Architecture

### 4.1 Authentication & Authorization
- **JWT Tokens**: Stateless authentication with refresh tokens
- **OAuth 2.0**: SSO integration with enterprise systems
- **RBAC**: Role-based access control (Agent, Admin, Super Admin)
- **API Keys**: Service-to-service authentication

### 4.2 Data Security
- **Encryption**: AES-256 for data at rest, TLS 1.3 for data in transit
- **Data Masking**: PII detection and anonymization
- **Audit Logging**: Comprehensive activity tracking
- **Access Controls**: Fine-grained permissions and data isolation

### 4.3 Infrastructure Security
- **Network Security**: VPC, security groups, and firewall rules
- **Container Security**: Image scanning and runtime protection
- **Secrets Management**: Encrypted storage of API keys and credentials
- **Compliance**: GDPR, SOC 2, and industry-specific requirements

## 5. Scalability & Performance

### 5.1 Horizontal Scaling
- **Microservices**: Independent scaling of components
- **Load Balancing**: Multiple API instances with health checks
- **Database Sharding**: Horizontal partitioning of data
- **CDN**: Content delivery for static assets

### 5.2 Caching Strategy
- **Redis Cache**: Query results, embeddings, and session data
- **Application Cache**: In-memory caching for frequently accessed data
- **CDN Cache**: Static content and API responses
- **Database Query Cache**: Optimized query result caching

### 5.3 Performance Optimization
- **Async Processing**: Non-blocking I/O operations
- **Connection Pooling**: Efficient database connection management
- **Batch Processing**: Bulk operations for document processing
- **GPU Acceleration**: Vector operations and model inference

## 6. Monitoring & Observability

### 6.1 Application Metrics
- **Performance**: Response times, throughput, error rates
- **Business**: User engagement, query success rates, feedback scores
- **Infrastructure**: CPU, memory, disk, network utilization
- **Custom**: RAG-specific metrics (retrieval accuracy, response quality)

### 6.2 Logging Strategy
- **Structured Logging**: JSON format with correlation IDs
- **Log Levels**: DEBUG, INFO, WARNING, ERROR, CRITICAL
- **Log Aggregation**: Centralized logging with ELK stack
- **Log Retention**: Configurable retention policies

### 6.3 Alerting
- **Threshold Alerts**: Performance and error rate monitoring
- **Anomaly Detection**: Unusual patterns in usage or performance
- **Business Alerts**: Critical system failures or data issues
- **Escalation**: Multi-level alerting with on-call rotation

## 7. Deployment Architecture

### 7.1 Container Strategy
- **Docker**: Containerized application components
- **Multi-stage Builds**: Optimized container images
- **Base Images**: Security-hardened base images
- **Image Scanning**: Vulnerability detection and remediation

### 7.2 Orchestration
- **Kubernetes**: Container orchestration and management
- **Helm Charts**: Application deployment and configuration
- **Service Mesh**: Istio for service communication
- **Auto-scaling**: HPA and VPA for dynamic scaling

### 7.3 CI/CD Pipeline
- **GitOps**: Git-based deployment automation
- **Testing**: Unit, integration, and end-to-end tests
- **Security Scanning**: SAST, DAST, and dependency scanning
- **Blue-Green Deployment**: Zero-downtime deployments

## 8. Disaster Recovery

### 8.1 Backup Strategy
- **Database Backups**: Automated daily backups with point-in-time recovery
- **Document Storage**: Multi-region replication
- **Configuration Backup**: Infrastructure as Code versioning
- **Testing**: Regular backup restoration testing

### 8.2 High Availability
- **Multi-AZ Deployment**: Cross-availability zone redundancy
- **Load Balancing**: Traffic distribution and failover
- **Database Replication**: Read replicas and failover clusters
- **Circuit Breakers**: Fault tolerance and graceful degradation

---

*This architecture document provides the technical foundation for implementing the HelpDeskPro RAG system. It should be reviewed and updated as the system evolves and requirements change.*
