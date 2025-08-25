"""Transcript API routes."""

import logging
from typing import List
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session

from ..db import get_db
from ..crud import get_turns_with_annotations, get_all_sessions
from ..schemas import UploadResponse, TurnWithAnnotation
from ..services.parsing import parse_file_content, validate_turns, get_session_ids

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post("/upload", response_model=UploadResponse)
async def upload_transcript(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """Upload a transcript file (CSV or TXT)."""
    try:
        # Read file content
        content = await file.read()
        content_str = content.decode('utf-8')
        
        # Parse file content
        turns = parse_file_content(content_str, file.filename)
        valid_turns = validate_turns(turns)
        
        if not valid_turns:
            raise HTTPException(status_code=400, detail="No valid turns found in file")
        
        # Store turns in database
        from ..crud import create_turn
        stored_turns = []
        for turn in valid_turns:
            try:
                stored_turn = create_turn(db, turn)
                stored_turns.append(stored_turn)
            except Exception as e:
                logger.warning(f"Failed to store turn {turn.turn_id}: {e}")
                continue
        
        # Get unique session IDs
        session_ids = get_session_ids(valid_turns)
        
        logger.info(f"Successfully uploaded {len(stored_turns)} turns from {len(session_ids)} sessions")
        
        return UploadResponse(
            session_ids=session_ids,
            total_turns=len(stored_turns),
            message=f"Successfully uploaded {len(stored_turns)} turns from {len(session_ids)} sessions"
        )
        
    except Exception as e:
        logger.error(f"Error uploading transcript: {e}")
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/{session_id}", response_model=List[TurnWithAnnotation])
async def get_transcript(
    session_id: str,
    db: Session = Depends(get_db)
):
    """Get transcript with annotations for a specific session."""
    try:
        turns_with_annotations = get_turns_with_annotations(db, session_id)
        
        if not turns_with_annotations:
            raise HTTPException(status_code=404, detail=f"Session {session_id} not found")
        
        return turns_with_annotations
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error retrieving transcript for session {session_id}: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/", response_model=List[str])
async def list_sessions(db: Session = Depends(get_db)):
    """List all available session IDs."""
    try:
        sessions = get_all_sessions(db)
        return sessions
        
    except Exception as e:
        logger.error(f"Error listing sessions: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")
