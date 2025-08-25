"""Pydantic schemas for API validation."""

from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field, validator

from .config import settings


class TurnBase(BaseModel):
    """Base turn schema."""
    session_id: str
    turn_id: int
    speaker: str
    text: str
    
    @validator('speaker')
    def validate_speaker(cls, v):
        if v not in ['TUTOR', 'STUDENT']:
            raise ValueError('speaker must be either "TUTOR" or "STUDENT"')
        return v


class TurnCreate(TurnBase):
    """Schema for creating a turn."""
    pass


class Turn(TurnBase):
    """Schema for turn response."""
    id: int
    created_at: datetime
    
    class Config:
        from_attributes = True


class AnnotationBase(BaseModel):
    """Base annotation schema."""
    session_id: str
    turn_id: int
    labels: List[str]
    confidence: float = Field(..., ge=0.0, le=1.0)
    rationale: str
    model: str = "gemini-pro"
    
    @validator('labels')
    def validate_labels(cls, v):
        valid_labels = settings.VALID_LABELS
        invalid_labels = [label for label in v if label not in valid_labels]
        if invalid_labels:
            raise ValueError(f'Invalid labels: {invalid_labels}. Valid labels: {valid_labels}')
        return v


class AnnotationCreate(AnnotationBase):
    """Schema for creating an annotation."""
    pass


class Annotation(AnnotationBase):
    """Schema for annotation response."""
    id: int
    created_at: datetime
    
    class Config:
        from_attributes = True


class TurnWithAnnotation(BaseModel):
    """Schema for turn with optional annotation."""
    id: int
    session_id: str
    turn_id: int
    speaker: str
    text: str
    created_at: datetime
    annotation: Optional[Annotation] = None
    
    class Config:
        from_attributes = True


class SessionAnalytics(BaseModel):
    """Schema for session analytics."""
    session_id: str
    total_turns: int
    tutor_turns: int
    student_turns: int
    annotated_turns: int
    label_distribution: dict
    average_confidence: float
    top_labels: List[str]


class UploadResponse(BaseModel):
    """Schema for upload response."""
    session_ids: List[str]
    total_turns: int
    message: str


class AnnotateResponse(BaseModel):
    """Schema for annotation response."""
    session_id: str
    total_tutor_turns: int
    annotated_turns: int
    failed_turns: int
    message: str


class HealthResponse(BaseModel):
    """Schema for health check response."""
    status: str
    timestamp: datetime
    version: str = "1.0.0"
