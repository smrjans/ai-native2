"""
Main Streamlit application for HelpDeskPro RAG UI.
"""

import streamlit as st
import requests
import json
import time
from datetime import datetime
from typing import Dict, List, Optional
import os
from io import BytesIO
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# API Configuration
API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8000")

# Initialize session state
if "authenticated" not in st.session_state:
    st.session_state.authenticated = False
if "access_token" not in st.session_state:
    st.session_state.access_token = None
if "user_info" not in st.session_state:
    st.session_state.user_info = None
if "conversation_id" not in st.session_state:
    st.session_state.conversation_id = None

def make_api_request(endpoint: str, method: str = "GET", data: Dict = None, files: Dict = None) -> Dict:
    """Make API request with authentication."""
    url = f"{API_BASE_URL}{endpoint}"
    headers = {}
    
    if st.session_state.access_token:
        headers["Authorization"] = f"Bearer {st.session_state.access_token}"
    
    try:
        if method == "GET":
            response = requests.get(url, headers=headers)
        elif method == "POST":
            if files:
                response = requests.post(url, headers=headers, files=files, data=data)
            else:
                headers["Content-Type"] = "application/json"
                response = requests.post(url, headers=headers, json=data)
        elif method == "DELETE":
            response = requests.delete(url, headers=headers)
        else:
            raise ValueError(f"Unsupported method: {method}")
        
        response.raise_for_status()
        return response.json()
    
    except requests.exceptions.RequestException as e:
        st.error(f"API Error: {str(e)}")
        return {}

def login_user(email: str, password: str) -> bool:
    """Login user and store session data."""
    response = make_api_request("/api/v1/auth/login", "POST", {
        "email": email,
        "password": password
    })
    
    if response and "access_token" in response:
        st.session_state.authenticated = True
        st.session_state.access_token = response["access_token"]
        st.session_state.user_info = {
            "email": response["email"],
            "user_id": response["user_id"]
        }
        return True
    return False

def logout_user():
    """Logout user and clear session data."""
    st.session_state.authenticated = False
    st.session_state.access_token = None
    st.session_state.user_info = None
    st.session_state.conversation_id = None
    if "messages" in st.session_state:
        st.session_state.messages = []

# Configure Streamlit page
st.set_page_config(
    page_title="HelpDeskPro RAG System",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .feature-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 1rem 0;
    }
    .status-success {
        color: #28a745;
        font-weight: bold;
    }
    .status-error {
        color: #dc3545;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)

def main():
    """Main application function."""
    
    # Check authentication
    if not st.session_state.authenticated:
        show_login_page()
        return
    
    # Header
    st.markdown('<h1 class="main-header">🤖 HelpDeskPro RAG System</h1>', unsafe_allow_html=True)
    
    # Sidebar navigation
    st.sidebar.title("Navigation")
    
    # User info
    if st.session_state.user_info:
        st.sidebar.success(f"Welcome, {st.session_state.user_info['email']}")
        if st.sidebar.button("Logout"):
            logout_user()
            st.rerun()
    
    page = st.sidebar.selectbox(
        "Choose a page",
        ["Home", "Document Upload", "Chat Interface", "Search", "Feedback Panel", "Admin Dashboard"]
    )
    
    # Display selected page
    if page == "Home":
        show_home_page()
    elif page == "Document Upload":
        show_document_upload()
    elif page == "Chat Interface":
        show_chat_interface()
    elif page == "Search":
        show_search_interface()
    elif page == "Feedback Panel":
        show_feedback_panel()
    elif page == "Admin Dashboard":
        show_admin_dashboard()

def show_login_page():
    """Display login page."""
    st.markdown('<h1 class="main-header">🔐 Login to HelpDeskPro RAG System</h1>', unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        st.markdown("### Welcome to HelpDeskPro RAG System")
        st.markdown("Please login to access the AI-powered knowledge assistant.")
        
        with st.form("login_form"):
            email = st.text_input("Email", value="agent@helpdeskpro.com")
            password = st.text_input("Password", type="password", value="password")
            submit_button = st.form_submit_button("Login", type="primary")
            
            if submit_button:
                with st.spinner("Logging in..."):
                    if login_user(email, password):
                        st.success("Login successful!")
                        st.rerun()
                    else:
                        st.error("Login failed. Please check your credentials.")

def show_home_page():
    """Display the home page."""
    
    st.markdown("## Welcome to HelpDeskPro RAG System")
    st.markdown("A powerful RAG-powered knowledge management system for support agents.")
    
    # Features overview
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("""
        <div class="feature-card">
            <h3>📄 Document Management</h3>
            <p>Upload and process PDF, DOCX, and Markdown documents with automatic text extraction and chunking.</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div class="feature-card">
            <h3>💬 Intelligent Chat</h3>
            <p>Ask questions and get accurate answers based on your knowledge base with source citations.</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown("""
        <div class="feature-card">
            <h3>📊 Feedback & Learning</h3>
            <p>Provide feedback to improve responses and escalate unresolved queries to experts.</p>
        </div>
        """, unsafe_allow_html=True)
    
    # System status
    st.markdown("## System Status")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Backend API", "🟢 Online", "Port 8000")
    
    with col2:
        st.metric("Vector Database", "🟢 Online", "Qdrant")
    
    with col3:
        st.metric("Background Jobs", "🟢 Running", "Celery")
    
    with col4:
        st.metric("Documents Processed", "0", "Ready for upload")
    
    # Quick start guide
    st.markdown("## Quick Start Guide")
    
    st.markdown("""
    1. **Upload Documents**: Go to the Document Upload page to add your knowledge base files
    2. **Start Chatting**: Use the Chat Interface to ask questions about your documents
    3. **Provide Feedback**: Rate responses to help improve the system
    4. **Monitor System**: Check the Admin Dashboard for system metrics and status
    """)

def show_document_upload():
    """Display the document upload page."""
    
    st.markdown("## 📄 Document Upload")
    st.markdown("Upload PDF, DOCX, or Markdown files to add them to your knowledge base.")
    
    # File upload
    uploaded_files = st.file_uploader(
        "Choose files to upload",
        type=['pdf', 'docx', 'md', 'txt'],
        accept_multiple_files=True,
        help="Supported formats: PDF, DOCX, Markdown, TXT"
    )
    
    if uploaded_files:
        for uploaded_file in uploaded_files:
            st.write(f"**File:** {uploaded_file.name}")
            st.write(f"**Size:** {uploaded_file.size} bytes")
            st.write(f"**Type:** {uploaded_file.type}")
            
            # Upload to API
            if st.button(f"Upload {uploaded_file.name}", key=f"upload_{uploaded_file.name}"):
                with st.spinner(f"Uploading {uploaded_file.name}..."):
                    files = {"file": (uploaded_file.name, uploaded_file, uploaded_file.type)}
                    data = {
                        "title": uploaded_file.name,
                        "description": f"Uploaded via Streamlit UI"
                    }
                    
                    response = make_api_request("/api/v1/documents/upload", "POST", data, files)
                    
                    if response and "id" in response:
                        st.success(f"Successfully uploaded {uploaded_file.name}")
                        st.info(f"Document ID: {response['id']}")
                        st.info("Document is being processed in the background...")
                    else:
                        st.error(f"Failed to upload {uploaded_file.name}")
    
    st.markdown("---")
    
    # Document list
    st.markdown("### Your Documents")
    
    if st.button("Refresh Documents"):
        st.rerun()
    
    # Get documents from API
    response = make_api_request("/api/v1/documents/")
    
    if response and "documents" in response:
        documents = response["documents"]
        
        if documents:
            for doc in documents:
                with st.expander(f"📄 {doc['file_name']} - {doc['status']}"):
                    col1, col2 = st.columns([3, 1])
                    
                    with col1:
                        st.write(f"**Type:** {doc['file_type']}")
                        st.write(f"**Size:** {doc['file_size']} bytes")
                        st.write(f"**Status:** {doc['status']}")
                        st.write(f"**Created:** {doc['created_at']}")
                        
                        if doc['status'] == 'completed':
                            st.success("✅ Processing completed")
                        elif doc['status'] == 'processing':
                            st.info("⏳ Processing in progress...")
                        elif doc['status'] == 'failed':
                            st.error("❌ Processing failed")
                    
                    with col2:
                        if st.button("Delete", key=f"delete_{doc['id']}"):
                            if make_api_request(f"/api/v1/documents/{doc['id']}", "DELETE"):
                                st.success("Document deleted")
                                st.rerun()
        else:
            st.info("No documents uploaded yet.")
    else:
        st.error("Failed to load documents.")

def show_chat_interface():
    """Display the chat interface page."""
    
    st.markdown("## 💬 Chat Interface")
    st.markdown("Ask questions about your documents and get intelligent responses.")
    
    # Create new conversation button
    col1, col2 = st.columns([3, 1])
    with col2:
        if st.button("New Conversation", type="primary"):
            st.session_state.conversation_id = None
            st.session_state.messages = []
            st.rerun()
    
    # Initialize session state for chat
    if "messages" not in st.session_state:
        st.session_state.messages = []
    
    # Display chat history
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
            
            if message["role"] == "assistant" and "sources" in message:
                with st.expander("📚 Sources"):
                    for source in message["sources"]:
                        st.write(f"**Document:** {source.get('document_id', 'Unknown')}")
                        st.write(f"**Score:** {source.get('score', 0):.3f}")
                        st.write(f"**Content:** {source.get('content', '')[:200]}...")
    
    # Chat input
    if prompt := st.chat_input("Ask a question about your documents..."):
        # Add user message
        st.session_state.messages.append({"role": "user", "content": prompt})
        
        # Create conversation if needed
        if not st.session_state.conversation_id:
            response = make_api_request("/api/v1/conversations", "POST", {
                "title": f"Chat - {datetime.now().strftime('%Y-%m-%d %H:%M')}",
                "agent_id": st.session_state.user_info["user_id"],
                "conversation_context": {}
            })
            
            if response and "id" in response:
                st.session_state.conversation_id = response["id"]
        
        # Send message to API
        if st.session_state.conversation_id:
            with st.spinner("AI is thinking..."):
                response = make_api_request(
                    f"/api/v1/conversations/{st.session_state.conversation_id}/chat",
                    "POST",
                    {
                        "message": prompt,
                        "context": {}
                    }
                )
                
                if response and "content" in response:
                    # Add assistant response
                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": response["content"],
                        "sources": response.get("sources", []),
                        "metadata": response.get("metadata", {})
                    })
                    st.rerun()

def show_search_interface():
    """Display the search interface page."""
    
    st.markdown("## 🔍 Semantic Search")
    st.markdown("Search across all your documents using semantic search.")
    
    # Search input
    search_query = st.text_input("Enter your search query", placeholder="Search across all documents...")
    
    col1, col2 = st.columns([3, 1])
    with col2:
        top_k = st.slider("Number of results", 1, 20, 5)
    
    if st.button("Search", type="primary") and search_query:
        with st.spinner("Searching..."):
            response = make_api_request("/api/v1/search/semantic", "POST", {
                "query": search_query,
                "top_k": top_k
            })
            
            if response and "results" in response:
                st.markdown(f"### Found {len(response['results'])} results")
                
                for i, result in enumerate(response['results']):
                    with st.expander(f"Result {i+1} - Score: {result['score']:.3f}"):
                        st.write(f"**Document ID:** {result['metadata'].get('document_id', 'Unknown')}")
                        st.write(f"**Content:** {result['content']}")
                        st.write(f"**Metadata:** {result['metadata']}")
            else:
                st.error("Search failed or no results found.")

def show_feedback_panel():
    """Display the feedback panel page."""
    
    st.markdown("## 📊 Feedback Panel")
    st.markdown("Rate responses and provide feedback to help improve the system.")
    
    # Feedback submission
    st.markdown("### Submit Feedback")
    
    if st.session_state.conversation_id:
        with st.form("feedback_form"):
            st.write("Rate the AI response:")
            
            col1, col2 = st.columns(2)
            with col1:
                rating = st.radio("Rating", ["HELPFUL", "NOT_HELPFUL"])
            with col2:
                query = st.text_input("Query", placeholder="What did you ask?")
            
            comments = st.text_area("Comments", placeholder="Additional feedback...")
            
            if st.form_submit_button("Submit Feedback"):
                response = make_api_request("/api/v1/feedback", "POST", {
                    "conversation_id": st.session_state.conversation_id,
                    "response_id": "latest",  # Would need to track this properly
                    "rating": rating,
                    "query": query,
                    "comments": comments
                })
                
                if response:
                    st.success("Feedback submitted successfully!")
                else:
                    st.error("Failed to submit feedback.")
    else:
        st.info("Start a conversation to submit feedback.")
    
    st.markdown("---")
    
    # Analytics
    st.markdown("### Feedback Analytics")
    
    if st.button("Load Analytics"):
        response = make_api_request("/api/v1/feedback/analytics")
        
        if response:
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.metric("Total Feedback", response.get("summary", {}).get("total_feedback", 0))
            
            with col2:
                avg_rating = response.get("summary", {}).get("average_rating", 0)
                st.metric("Average Rating", f"{avg_rating:.2f}")
            
            with col3:
                helpful = response.get("summary", {}).get("rating_distribution", {}).get("HELPFUL", 0)
                st.metric("Helpful Responses", helpful)
            
            # Rating distribution
            rating_dist = response.get("summary", {}).get("rating_distribution", {})
            if rating_dist:
                st.bar_chart(rating_dist)
        else:
            st.error("Failed to load analytics.")

def show_admin_dashboard():
    """Display the admin dashboard page."""
    
    st.markdown("## 📊 Admin Dashboard")
    st.markdown("Monitor system performance and manage the knowledge base.")
    
    # System health
    st.markdown("### System Health")
    
    if st.button("Check System Health"):
        response = make_api_request("/health")
        
        if response:
            st.success("✅ System is healthy")
            st.json(response)
        else:
            st.error("❌ System health check failed")
    
    # Document statistics
    st.markdown("### Document Statistics")
    
    response = make_api_request("/api/v1/documents/")
    
    if response and "documents" in response:
        documents = response["documents"]
        
        # Count by status
        status_counts = {}
        for doc in documents:
            status = doc['status']
            status_counts[status] = status_counts.get(status, 0) + 1
        
        if status_counts:
            st.bar_chart(status_counts)
        
        # Total documents
        st.metric("Total Documents", len(documents))
        
        # Processing status
        processing = status_counts.get('processing', 0)
        completed = status_counts.get('completed', 0)
        failed = status_counts.get('failed', 0)
        
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Processing", processing)
        with col2:
            st.metric("Completed", completed)
        with col3:
            st.metric("Failed", failed)
    
    # Feedback analytics
    st.markdown("### Feedback Analytics")
    
    if st.button("Load Feedback Analytics"):
        response = make_api_request("/api/v1/feedback/analytics")
        
        if response:
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.metric("Total Feedback", response.get("summary", {}).get("total_feedback", 0))
            
            with col2:
                avg_rating = response.get("summary", {}).get("average_rating", 0)
                st.metric("Average Rating", f"{avg_rating:.2f}")
            
            with col3:
                helpful = response.get("summary", {}).get("rating_distribution", {}).get("HELPFUL", 0)
                st.metric("Helpful Responses", helpful)
            
            # Rating distribution
            rating_dist = response.get("summary", {}).get("rating_distribution", {})
            if rating_dist:
                st.bar_chart(rating_dist)
        else:
            st.error("Failed to load feedback analytics.")

if __name__ == "__main__":
    main()
