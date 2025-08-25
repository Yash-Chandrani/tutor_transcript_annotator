"""Annotation API routes."""

import logging
from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session

from ..db import get_db
from ..crud import get_unannotated_tutor_turns, create_annotation, get_tutor_turns_by_session
from ..schemas import AnnotateResponse, AnnotationCreate
from ..services.annotator import OllamaAnnotator
from ..config import settings

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post("/{session_id}", response_model=AnnotateResponse)
async def annotate_session(
    session_id: str,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """Trigger annotation for a specific session."""
    try:
        # Get unannotated tutor turns
        unannotated_turns = get_unannotated_tutor_turns(db, session_id)
        
        if not unannotated_turns:
            # Check if session exists
            tutor_turns = get_tutor_turns_by_session(db, session_id)
            if not tutor_turns:
                raise HTTPException(status_code=404, detail=f"Session {session_id} not found")
            else:
                return AnnotateResponse(
                    session_id=session_id,
                    total_tutor_turns=len(tutor_turns),
                    annotated_turns=len(tutor_turns),
                    failed_turns=0,
                    message="All tutor turns already annotated"
                )
        
        # Initialize annotator
        annotator = OllamaAnnotator()
        
        # Annotate turns
        annotations_data = annotator.annotate_session(unannotated_turns)
        
        # Store annotations in database
        successful_annotations = 0
        failed_annotations = 0
        
        for annotation_data in annotations_data:
            try:
                # Validate labels
                valid_labels = annotator.validate_labels(annotation_data["labels"])
                
                if not valid_labels:
                    logger.warning(f"No valid labels for turn {annotation_data['turn_id']}")
                    failed_annotations += 1
                    continue
                
                # Create annotation
                annotation = AnnotationCreate(
                    session_id=annotation_data["session_id"],
                    turn_id=annotation_data["turn_id"],
                    labels=valid_labels,
                    confidence=annotation_data["confidence"],
                    rationale=annotation_data["rationale"],
                    model=settings.OLLAMA_MODEL
                )
                
                create_annotation(db, annotation)
                successful_annotations += 1
                
            except Exception as e:
                logger.error(f"Failed to store annotation for turn {annotation_data.get('turn_id', 'unknown')}: {e}")
                failed_annotations += 1
        
        total_tutor_turns = len(get_tutor_turns_by_session(db, session_id))
        
        logger.info(f"Annotation completed for session {session_id}: {successful_annotations} successful, {failed_annotations} failed")
        
        return AnnotateResponse(
            session_id=session_id,
            total_tutor_turns=total_tutor_turns,
            annotated_turns=successful_annotations,
            failed_turns=failed_annotations,
            message=f"Annotation completed: {successful_annotations} successful, {failed_annotations} failed"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error annotating session {session_id}: {e}")
        raise HTTPException(status_code=500, detail=f"Annotation failed: {str(e)}")


@router.get("/status/{session_id}")
async def get_annotation_status(
    session_id: str,
    db: Session = Depends(get_db)
):
    """Get annotation status for a session."""
    try:
        # Get all tutor turns
        tutor_turns = get_tutor_turns_by_session(db, session_id)
        
        if not tutor_turns:
            raise HTTPException(status_code=404, detail=f"Session {session_id} not found")
        
        # Get unannotated turns
        unannotated_turns = get_unannotated_tutor_turns(db, session_id)
        
        total_tutor_turns = len(tutor_turns)
        annotated_turns = total_tutor_turns - len(unannotated_turns)
        progress_percentage = (annotated_turns / total_tutor_turns * 100) if total_tutor_turns > 0 else 0
        
        return {
            "session_id": session_id,
            "total_tutor_turns": total_tutor_turns,
            "annotated_turns": annotated_turns,
            "unannotated_turns": len(unannotated_turns),
            "progress_percentage": round(progress_percentage, 1),
            "status": "complete" if len(unannotated_turns) == 0 else "incomplete"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting annotation status for session {session_id}: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")
