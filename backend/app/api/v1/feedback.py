"""
Feedback collection API endpoints for HelpDeskPro RAG system.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
import uuid

from app.core.dependencies import get_database, get_current_active_user
from app.models.schemas import (
    FeedbackCreate,
    FeedbackResponse,
    FeedbackListResponse
)
from app.models.database import Feedback, Escalation
from app.core.exceptions import HelpDeskProException

router = APIRouter()


@router.post("/", response_model=FeedbackResponse, tags=["feedback"])
async def submit_feedback(
    feedback_data: FeedbackCreate,
    db: Session = Depends(get_database),
    current_user: dict = Depends(get_current_active_user)
) -> FeedbackResponse:
    """
    Submit feedback for an AI response.
    
    Args:
        feedback_data: Feedback data
        db: Database session
        current_user: Current authenticated user
        
    Returns:
        Created feedback information
    """
    feedback = Feedback(
        conversation_id=feedback_data.conversation_id,
        response_id=feedback_data.response_id,
        rating=feedback_data.rating,
        query=feedback_data.query,
        sources=feedback_data.sources,
        ai_response=feedback_data.ai_response,
        comments=feedback_data.comments
    )
    
    db.add(feedback)
    db.commit()
    db.refresh(feedback)
    
    # If feedback is NOT_HELPFUL, create escalation
    if feedback_data.rating == "NOT_HELPFUL":
        escalation = Escalation(
            feedback_id=feedback.id,
            query=feedback_data.query,
            status="pending"
        )
        db.add(escalation)
        db.commit()
        
        # TODO: Trigger background job to call external escalation service
    
    return FeedbackResponse(
        id=feedback.id,
        conversation_id=feedback.conversation_id,
        response_id=feedback.response_id,
        rating=feedback.rating,
        query=feedback.query,
        sources=feedback.sources,
        ai_response=feedback.ai_response,
        comments=feedback.comments,
        created_at=feedback.created_at
    )


@router.get("/", response_model=FeedbackListResponse, tags=["feedback"])
async def list_feedback(
    page: int = 1,
    limit: int = 20,
    rating: Optional[str] = None,
    db: Session = Depends(get_database),
    current_user: dict = Depends(get_current_active_user)
) -> FeedbackListResponse:
    """
    List feedback with pagination and filtering.
    
    Args:
        page: Page number (1-based)
        limit: Number of feedback items per page
        rating: Filter by feedback rating
        db: Database session
        current_user: Current authenticated user
        
    Returns:
        List of feedback with pagination info
    """
    query = db.query(Feedback)
    
    # Filter by rating if provided
    if rating:
        query = query.filter(Feedback.rating == rating)
    
    # Get total count
    total = query.count()
    
    # Apply pagination
    offset = (page - 1) * limit
    feedback_items = query.offset(offset).limit(limit).all()
    
    # Convert to response format
    feedback_responses = [
        FeedbackResponse(
            id=fb.id,
            conversation_id=fb.conversation_id,
            response_id=fb.response_id,
            rating=fb.rating,
            query=fb.query,
            sources=fb.sources,
            ai_response=fb.ai_response,
            comments=fb.comments,
            created_at=fb.created_at
        )
        for fb in feedback_items
    ]
    
    return FeedbackListResponse(
        feedback=feedback_responses,
        total=total,
        page=page,
        limit=limit
    )


@router.get("/analytics", tags=["feedback"])
async def get_feedback_analytics(
    date_from: Optional[str] = None,
    date_to: Optional[str] = None,
    db: Session = Depends(get_database),
    current_user: dict = Depends(get_current_active_user)
) -> dict:
    """
    Get feedback analytics and statistics.
    
    Args:
        date_from: Start date for analytics (ISO format)
        date_to: End date for analytics (ISO format)
        db: Database session
        current_user: Current authenticated user
        
    Returns:
        Feedback analytics data
    """
    # Get all feedback
    query = db.query(Feedback)
    
    # Apply date filters if provided
    if date_from:
        query = query.filter(Feedback.created_at >= datetime.fromisoformat(date_from))
    if date_to:
        query = query.filter(Feedback.created_at <= datetime.fromisoformat(date_to))
    
    feedback_items = query.all()
    
    # Calculate statistics
    total_feedback = len(feedback_items)
    helpful_count = len([fb for fb in feedback_items if fb.rating == "HELPFUL"])
    not_helpful_count = len([fb for fb in feedback_items if fb.rating == "NOT_HELPFUL"])
    
    average_rating = helpful_count / total_feedback if total_feedback > 0 else 0
    
    # Rating distribution
    rating_distribution = {
        "HELPFUL": helpful_count,
        "NOT_HELPFUL": not_helpful_count
    }
    
    # Daily ratings (mock data for now)
    daily_ratings = [
        {
            "date": "2024-01-15",
            "average_rating": 0.8,
            "count": 10
        },
        {
            "date": "2024-01-16",
            "average_rating": 0.75,
            "count": 15
        }
    ]
    
    return {
        "summary": {
            "total_feedback": total_feedback,
            "average_rating": round(average_rating, 2),
            "rating_distribution": rating_distribution
        },
        "trends": {
            "daily_ratings": daily_ratings
        }
    }


@router.get("/{feedback_id}", response_model=FeedbackResponse, tags=["feedback"])
async def get_feedback(
    feedback_id: str,
    db: Session = Depends(get_database),
    current_user: dict = Depends(get_current_active_user)
) -> FeedbackResponse:
    """
    Get feedback by ID.
    
    Args:
        feedback_id: Feedback ID
        db: Database session
        current_user: Current authenticated user
        
    Returns:
        Feedback information
        
    Raises:
        HTTPException: If feedback not found
    """
    feedback = db.query(Feedback).filter(Feedback.id == feedback_id).first()
    
    if not feedback:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Feedback not found"
        )
    
    return FeedbackResponse(
        id=feedback.id,
        conversation_id=feedback.conversation_id,
        response_id=feedback.response_id,
        rating=feedback.rating,
        query=feedback.query,
        sources=feedback.sources,
        ai_response=feedback.ai_response,
        comments=feedback.comments,
        created_at=feedback.created_at
    )










