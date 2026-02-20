# API Specifications - HelpDeskPro RAG System

## 1. API Overview

**Base URL**: `https://api.helpdeskpro.com/v1`  
**Authentication**: Bearer Token (JWT)  
**Content-Type**: `application/json`  
**Rate Limiting**: 1000 requests/hour per user

## 2. Authentication Endpoints

### 2.1 Authentication
```http
POST /auth/login
Content-Type: application/json

{
  "email": "agent@helpdeskpro.com",
  "password": "secure_password"
}

Response:
{
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
  "refresh_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
  "token_type": "bearer",
  "expires_in": 3600,
  "user": {
    "id": "uuid",
    "email": "agent@helpdeskpro.com",
    "role": "agent",
    "name": "John Doe"
  }
}
```

```http
POST /auth/refresh
Content-Type: application/json

{
  "refresh_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9..."
}

Response:
{
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
  "token_type": "bearer",
  "expires_in": 3600
}
```

```http
POST /auth/logout
Authorization: Bearer <access_token>

Response:
{
  "message": "Successfully logged out"
}
```

## 3. Document Management Endpoints

### 3.1 Document Upload
```http
POST /documents/upload
Authorization: Bearer <access_token>
Content-Type: multipart/form-data

Form Data:
- file: <binary_file>
- title: "User Manual v2.1"
- description: "Updated user manual with new features"
- category: "manuals"
- tags: ["user-guide", "v2.1", "features"]

Response:
{
  "document_id": "uuid",
  "title": "User Manual v2.1",
  "status": "processing",
  "file_size": 1024000,
  "file_type": "pdf",
  "uploaded_at": "2024-01-15T10:30:00Z",
  "estimated_processing_time": "2-3 minutes"
}
```

### 3.2 Document Status
```http
GET /documents/{document_id}/status
Authorization: Bearer <access_token>

Response:
{
  "document_id": "uuid",
  "status": "completed",
  "progress": 100,
  "chunks_created": 45,
  "embeddings_generated": 45,
  "processing_time": "2m 15s",
  "error": null
}
```

### 3.3 Document List
```http
GET /documents
Authorization: Bearer <access_token>
Query Parameters:
- page: 1 (default)
- limit: 20 (default, max 100)
- category: "manuals" (optional)
- status: "completed" (optional)
- search: "user manual" (optional)

Response:
{
  "documents": [
    {
      "document_id": "uuid",
      "title": "User Manual v2.1",
      "description": "Updated user manual with new features",
      "category": "manuals",
      "tags": ["user-guide", "v2.1", "features"],
      "file_type": "pdf",
      "file_size": 1024000,
      "status": "completed",
      "chunks_count": 45,
      "created_at": "2024-01-15T10:30:00Z",
      "updated_at": "2024-01-15T10:32:15Z"
    }
  ],
  "pagination": {
    "page": 1,
    "limit": 20,
    "total": 150,
    "pages": 8
  }
}
```

### 3.4 Document Details
```http
GET /documents/{document_id}
Authorization: Bearer <access_token>

Response:
{
  "document_id": "uuid",
  "title": "User Manual v2.1",
  "description": "Updated user manual with new features",
  "content": "Full document content...",
  "metadata": {
    "author": "Technical Writing Team",
    "version": "2.1",
    "last_modified": "2024-01-10T14:20:00Z",
    "word_count": 15000,
    "page_count": 25
  },
  "chunks": [
    {
      "chunk_id": "uuid",
      "content": "Chunk content...",
      "chunk_index": 0,
      "metadata": {
        "section": "Introduction",
        "page": 1
      }
    }
  ],
  "created_at": "2024-01-15T10:30:00Z",
  "updated_at": "2024-01-15T10:32:15Z"
}
```

### 3.5 Document Delete
```http
DELETE /documents/{document_id}
Authorization: Bearer <access_token>

Response:
{
  "message": "Document deleted successfully",
  "document_id": "uuid"
}
```

## 4. Conversation Endpoints

### 4.1 Create Conversation
```http
POST /conversations
Authorization: Bearer <access_token>
Content-Type: application/json

{
  "title": "Customer Support Query",
  "initial_message": "How do I reset my password?"
}

Response:
{
  "conversation_id": "uuid",
  "title": "Customer Support Query",
  "agent_id": "uuid",
  "created_at": "2024-01-15T10:30:00Z",
  "is_active": true,
  "message_count": 1
}
```

### 4.2 Send Message
```http
POST /conversations/{conversation_id}/messages
Authorization: Bearer <access_token>
Content-Type: application/json

{
  "content": "How do I reset my password?",
  "context": {
    "customer_id": "12345",
    "priority": "high"
  }
}

Response:
{
  "message_id": "uuid",
  "conversation_id": "uuid",
  "role": "user",
  "content": "How do I reset my password?",
  "context": {
    "customer_id": "12345",
    "priority": "high"
  },
  "created_at": "2024-01-15T10:30:00Z"
}
```

### 4.3 Get AI Response
```http
POST /conversations/{conversation_id}/chat
Authorization: Bearer <access_token>
Content-Type: application/json

{
  "message": "How do I reset my password?",
  "context": {
    "customer_id": "12345",
    "priority": "high"
  },
  "options": {
    "max_tokens": 500,
    "temperature": 0.7,
    "include_sources": true,
    "search_filters": {
      "categories": ["manuals", "faq"],
      "date_range": {
        "start": "2024-01-01",
        "end": "2024-12-31"
      }
    }
  }
}

Response:
{
  "response_id": "uuid",
  "conversation_id": "uuid",
  "content": "To reset your password, follow these steps:\n\n1. Go to the login page\n2. Click 'Forgot Password'\n3. Enter your email address\n4. Check your email for reset instructions\n5. Follow the link and create a new password",
  "sources": [
    {
      "document_id": "uuid",
      "title": "Password Reset Guide",
      "chunk_id": "uuid",
      "content": "Password reset instructions...",
      "relevance_score": 0.95,
      "page": 5
    }
  ],
  "metadata": {
    "model_used": "gpt-4",
    "processing_time": "1.2s",
    "tokens_used": 150,
    "confidence_score": 0.92
  },
  "created_at": "2024-01-15T10:30:05Z"
}
```

### 4.4 Get Conversation History
```http
GET /conversations/{conversation_id}/messages
Authorization: Bearer <access_token>
Query Parameters:
- page: 1 (default)
- limit: 50 (default, max 100)
- include_context: true (optional)

Response:
{
  "messages": [
    {
      "message_id": "uuid",
      "role": "user",
      "content": "How do I reset my password?",
      "context": {
        "customer_id": "12345",
        "priority": "high"
      },
      "created_at": "2024-01-15T10:30:00Z"
    },
    {
      "message_id": "uuid",
      "role": "assistant",
      "content": "To reset your password, follow these steps...",
      "sources": [...],
      "metadata": {...},
      "created_at": "2024-01-15T10:30:05Z"
    }
  ],
  "pagination": {
    "page": 1,
    "limit": 50,
    "total": 25,
    "pages": 1
  }
}
```

### 4.5 List Conversations
```http
GET /conversations
Authorization: Bearer <access_token>
Query Parameters:
- page: 1 (default)
- limit: 20 (default, max 100)
- status: "active" (optional: active, archived)
- search: "password" (optional)
- date_from: "2024-01-01" (optional)
- date_to: "2024-01-31" (optional)

Response:
{
  "conversations": [
    {
      "conversation_id": "uuid",
      "title": "Customer Support Query",
      "agent_id": "uuid",
      "agent_name": "John Doe",
      "message_count": 25,
      "last_message_at": "2024-01-15T10:30:05Z",
      "is_active": true,
      "created_at": "2024-01-15T10:30:00Z"
    }
  ],
  "pagination": {
    "page": 1,
    "limit": 20,
    "total": 150,
    "pages": 8
  }
}
```

## 5. Feedback Endpoints

### 5.1 Submit Feedback
```http
POST /feedback
Authorization: Bearer <access_token>
Content-Type: application/json

{
  "conversation_id": "uuid",
  "response_id": "uuid",
  "rating": 5,
  "category": "accuracy",
  "comments": "Very helpful and accurate response",
  "sources_feedback": [
    {
      "source_id": "uuid",
      "was_helpful": true,
      "relevance_score": 5
    }
  ]
}

Response:
{
  "feedback_id": "uuid",
  "conversation_id": "uuid",
  "response_id": "uuid",
  "rating": 5,
  "category": "accuracy",
  "comments": "Very helpful and accurate response",
  "created_at": "2024-01-15T10:35:00Z"
}
```

### 5.2 Get Feedback Analytics
```http
GET /feedback/analytics
Authorization: Bearer <access_token>
Query Parameters:
- date_from: "2024-01-01" (optional)
- date_to: "2024-01-31" (optional)
- category: "accuracy" (optional)
- agent_id: "uuid" (optional)

Response:
{
  "summary": {
    "total_feedback": 1250,
    "average_rating": 4.2,
    "rating_distribution": {
      "5": 450,
      "4": 380,
      "3": 250,
      "2": 120,
      "1": 50
    }
  },
  "by_category": {
    "accuracy": {
      "average_rating": 4.3,
      "total_count": 500
    },
    "relevance": {
      "average_rating": 4.1,
      "total_count": 450
    },
    "completeness": {
      "average_rating": 4.0,
      "total_count": 300
    }
  },
  "trends": {
    "daily_ratings": [
      {
        "date": "2024-01-15",
        "average_rating": 4.2,
        "count": 45
      }
    ]
  }
}
```

## 6. Search Endpoints

### 6.1 Semantic Search
```http
POST /search/semantic
Authorization: Bearer <access_token>
Content-Type: application/json

{
  "query": "password reset instructions",
  "filters": {
    "categories": ["manuals", "faq"],
    "date_range": {
      "start": "2024-01-01",
      "end": "2024-12-31"
    },
    "document_types": ["pdf", "html"]
  },
  "options": {
    "max_results": 10,
    "min_similarity": 0.7,
    "include_content": true
  }
}

Response:
{
  "query": "password reset instructions",
  "results": [
    {
      "document_id": "uuid",
      "title": "Password Reset Guide",
      "chunk_id": "uuid",
      "content": "Password reset instructions...",
      "similarity_score": 0.95,
      "metadata": {
        "category": "manuals",
        "page": 5,
        "section": "Account Management"
      }
    }
  ],
  "total_results": 8,
  "search_time": "0.15s"
}
```

### 6.2 Hybrid Search
```http
POST /search/hybrid
Authorization: Bearer <access_token>
Content-Type: application/json

{
  "query": "password reset",
  "semantic_weight": 0.7,
  "keyword_weight": 0.3,
  "filters": {
    "categories": ["manuals"]
  },
  "options": {
    "max_results": 10,
    "include_content": true
  }
}

Response:
{
  "query": "password reset",
  "results": [
    {
      "document_id": "uuid",
      "title": "Password Reset Guide",
      "chunk_id": "uuid",
      "content": "Password reset instructions...",
      "semantic_score": 0.95,
      "keyword_score": 0.88,
      "combined_score": 0.93,
      "metadata": {...}
    }
  ],
  "total_results": 8,
  "search_time": "0.25s"
}
```

## 7. Admin Endpoints

### 7.1 System Status
```http
GET /admin/status
Authorization: Bearer <admin_token>

Response:
{
  "system_status": "healthy",
  "components": {
    "database": "healthy",
    "vector_db": "healthy",
    "llm_service": "healthy",
    "background_jobs": "healthy"
  },
  "metrics": {
    "active_users": 45,
    "documents_processed": 1250,
    "queries_today": 850,
    "average_response_time": "1.2s"
  },
  "last_updated": "2024-01-15T10:30:00Z"
}
```

### 7.2 Background Jobs
```http
GET /admin/jobs
Authorization: Bearer <admin_token>
Query Parameters:
- status: "running" (optional: pending, running, completed, failed)
- job_type: "document_processing" (optional)
- page: 1 (default)
- limit: 20 (default)

Response:
{
  "jobs": [
    {
      "job_id": "uuid",
      "job_type": "document_processing",
      "status": "running",
      "progress": 75,
      "created_at": "2024-01-15T10:30:00Z",
      "started_at": "2024-01-15T10:30:05Z",
      "estimated_completion": "2024-01-15T10:32:00Z",
      "parameters": {
        "document_id": "uuid",
        "file_path": "/uploads/document.pdf"
      }
    }
  ],
  "pagination": {
    "page": 1,
    "limit": 20,
    "total": 150,
    "pages": 8
  }
}
```

### 7.3 System Configuration
```http
GET /admin/config
Authorization: Bearer <admin_token>

Response:
{
  "rag_settings": {
    "chunk_size": 1000,
    "chunk_overlap": 200,
    "max_tokens": 500,
    "temperature": 0.7,
    "top_k": 5
  },
  "embedding_settings": {
    "model": "text-embedding-ada-002",
    "dimensions": 1536,
    "batch_size": 100
  },
  "llm_settings": {
    "provider": "openai",
    "model": "gpt-4",
    "max_tokens": 500,
    "temperature": 0.7
  }
}
```

```http
PUT /admin/config
Authorization: Bearer <admin_token>
Content-Type: application/json

{
  "rag_settings": {
    "chunk_size": 1200,
    "chunk_overlap": 250,
    "max_tokens": 600,
    "temperature": 0.8,
    "top_k": 7
  }
}

Response:
{
  "message": "Configuration updated successfully",
  "updated_at": "2024-01-15T10:30:00Z"
}
```

## 8. WebSocket Endpoints

### 8.1 Real-time Chat
```javascript
// WebSocket Connection
const ws = new WebSocket('wss://api.helpdeskpro.com/v1/ws/chat');

// Join conversation
ws.send(JSON.stringify({
  type: 'join_conversation',
  conversation_id: 'uuid',
  token: 'bearer_token'
}));

// Send message
ws.send(JSON.stringify({
  type: 'send_message',
  conversation_id: 'uuid',
  content: 'How do I reset my password?',
  context: {
    customer_id: '12345'
  }
}));

// Receive messages
ws.onmessage = (event) => {
  const data = JSON.parse(event.data);
  switch(data.type) {
    case 'message_received':
      // Handle incoming message
      break;
    case 'ai_response':
      // Handle AI response
      break;
    case 'typing_indicator':
      // Handle typing indicator
      break;
  }
};
```

## 9. Error Responses

### 9.1 Standard Error Format
```json
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Invalid input data",
    "details": {
      "field": "email",
      "issue": "Invalid email format"
    },
    "request_id": "uuid",
    "timestamp": "2024-01-15T10:30:00Z"
  }
}
```

### 9.2 HTTP Status Codes
- `200` - Success
- `201` - Created
- `400` - Bad Request
- `401` - Unauthorized
- `403` - Forbidden
- `404` - Not Found
- `422` - Validation Error
- `429` - Rate Limited
- `500` - Internal Server Error
- `503` - Service Unavailable

## 10. Rate Limiting

### 10.1 Rate Limits
- **Authentication**: 10 requests/minute
- **Document Upload**: 5 requests/minute
- **Chat/Conversation**: 100 requests/minute
- **Search**: 200 requests/minute
- **Admin Operations**: 50 requests/minute

### 10.2 Rate Limit Headers
```http
X-RateLimit-Limit: 1000
X-RateLimit-Remaining: 999
X-RateLimit-Reset: 1642248600
X-RateLimit-Retry-After: 60
```

---

*This API specification provides comprehensive documentation for all endpoints in the HelpDeskPro RAG system. It should be used as a reference for frontend development and integration testing.*
