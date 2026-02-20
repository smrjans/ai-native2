2. Core Functional Requirements 

 

2.1 Document Ingestion & Retrieval 

Agents can upload documents (PDF, DOCX, or Markdown). 

A background job generates embeddings for these docs and stores them in a vector database (e.g., Qdrant). 

Metadata (file name, upload time, owner) should be stored in a relational DB. 

 

2.2 RAG-based Q&A 

A user can ask questions via API or UI. 

The system retrieves the most relevant chunks from the knowledge base and provides an AI-generated response citing the retrieved sources. 

Conversation threads should be supported: 

When a user returns, they can resume a thread and continue querying in the same context. 

 

2.3 Feedback Logging 

Users should be able to provide feedback (HELPFUL / NOT_HELPFUL) on answers. 

Feedback must be stored with reference to the query, sources, and AI-generated response for later analysis. 

 

2.4 Asynchronous Background Jobs 

 

Embedding Generation: Triggered when a new document is uploaded. 

Escalation Process: When feedback is submitted as NOT_HELPFUL, simulate a background API call to a mock “expert escalation service” (external API) that logs the unresolved query for manual handling. 

 

2.5 Third-Party Integrations 

Search API: Simulate calling an external enterprise search service as a fallback when RAG retrieval does not return relevant results. 

2.6 RAG Evaluation 

Use open-source frameworks to evaluate the RAG application. 

 

2.7 UI Expectation 

User should be able to upload document at the beginning or later 

Chat Interface 

Feedback interface 

Other required elements to make the application complete 