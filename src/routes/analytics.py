"""Analytics API routes."""

import logging
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..db import get_db
from ..crud import get_session_analytics, get_turns_by_session, get_annotations_by_session
from ..schemas import SessionAnalytics
from ..services.analytics import TranscriptAnalytics

logger = logging.getLogger(__name__)

router = APIRouter()


@router.get("/session/{session_id}", response_model=SessionAnalytics)
async def get_session_analytics_endpoint(
    session_id: str,
    db: Session = Depends(get_db)
):
    """Get analytics for a specific session."""
    try:
        # Get basic analytics from CRUD
        analytics_data = get_session_analytics(db, session_id)
        
        if not analytics_data:
            raise HTTPException(status_code=404, detail=f"Session {session_id} not found")
        
        # Get detailed analytics using the analytics service
        turns = get_turns_by_session(db, session_id)
        annotations = get_annotations_by_session(db, session_id)
        
        # Generate comprehensive summary
        summary = TranscriptAnalytics.generate_session_summary(turns, annotations)
        
        return SessionAnalytics(
            session_id=session_id,
            total_turns=analytics_data["total_turns"],
            tutor_turns=analytics_data["tutor_turns"],
            student_turns=analytics_data["student_turns"],
            annotated_turns=analytics_data["annotated_turns"],
            label_distribution=analytics_data["label_distribution"],
            average_confidence=analytics_data["average_confidence"],
            top_labels=analytics_data["top_labels"]
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting analytics for session {session_id}: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/summary")
async def get_analytics_summary(db: Session = Depends(get_db)):
    """Get summary analytics across all sessions."""
    try:
        # This would be implemented to show overall statistics
        # For now, return a simple summary
        return {
            "message": "Analytics summary endpoint - to be implemented",
            "available_endpoints": [
                "/analytics/session/{session_id}"
            ]
        }
        
    except Exception as e:
        logger.error(f"Error getting analytics summary: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")
