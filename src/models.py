"""SQLAlchemy database models."""

from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, Float, DateTime, JSON, Index
from sqlalchemy.sql import func

from .db import Base


class Turn(Base):
    """Model for transcript turns."""
    
    __tablename__ = "turns"
    
    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(String, nullable=False, index=True)
    turn_id = Column(Integer, nullable=False)
    speaker = Column(String, nullable=False)  # "TUTOR" or "STUDENT"
    text = Column(Text, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Unique constraint on session_id + turn_id
    __table_args__ = (
        Index('idx_session_turn', 'session_id', 'turn_id', unique=True),
    )


class Annotation(Base):
    """Model for LLM-generated annotations."""
    
    __tablename__ = "annotations"
    
    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(String, nullable=False, index=True)
    turn_id = Column(Integer, nullable=False)
    labels = Column(JSON, nullable=False)  # List of strings
    confidence = Column(Float, nullable=False)  # 0.0 to 1.0
    rationale = Column(Text, nullable=False)
    model = Column(String, nullable=False, default="llama3.2:latest")
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Unique constraint on session_id + turn_id
    __table_args__ = (
        Index('idx_annotation_session_turn', 'session_id', 'turn_id', unique=True),
    )
