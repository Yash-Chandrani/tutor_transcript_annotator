"""Tests for Pydantic schemas."""

import pytest
from pydantic import ValidationError

from src.schemas import TurnCreate, AnnotationCreate, TurnWithAnnotation


class TestTurnCreate:
    """Test TurnCreate schema."""
    
    def test_valid_turn(self):
        """Test valid turn creation."""
        turn_data = {
            "session_id": "S1",
            "turn_id": 1,
            "speaker": "TUTOR",
            "text": "Hello, how are you doing?"
        }
        
        turn = TurnCreate(**turn_data)
        assert turn.session_id == "S1"
        assert turn.turn_id == 1
        assert turn.speaker == "TUTOR"
        assert turn.text == "Hello, how are you doing?"
    
    def test_invalid_speaker(self):
        """Test invalid speaker validation."""
        turn_data = {
            "session_id": "S1",
            "turn_id": 1,
            "speaker": "INVALID",
            "text": "Hello, how are you doing?"
        }
        
        with pytest.raises(ValidationError):
            TurnCreate(**turn_data)
    
    def test_missing_fields(self):
        """Test missing required fields."""
        turn_data = {
            "session_id": "S1",
            "turn_id": 1
            # Missing speaker and text
        }
        
        with pytest.raises(ValidationError):
            TurnCreate(**turn_data)


class TestAnnotationCreate:
    """Test AnnotationCreate schema."""
    
    def test_valid_annotation(self):
        """Test valid annotation creation."""
        annotation_data = {
            "session_id": "S1",
            "turn_id": 1,
            "labels": ["HINT", "EXPLAIN"],
            "confidence": 0.85,
            "rationale": "Tutor provides a hint and explains the concept"
        }
        
        annotation = AnnotationCreate(**annotation_data)
        assert annotation.session_id == "S1"
        assert annotation.turn_id == 1
        assert annotation.labels == ["HINT", "EXPLAIN"]
        assert annotation.confidence == 0.85
        assert annotation.rationale == "Tutor provides a hint and explains the concept"
        assert annotation.model == "gemini-pro"  # Default value
    
    def test_invalid_confidence(self):
        """Test invalid confidence validation."""
        annotation_data = {
            "session_id": "S1",
            "turn_id": 1,
            "labels": ["HINT"],
            "confidence": 1.5,  # Invalid: > 1.0
            "rationale": "Test rationale"
        }
        
        with pytest.raises(ValidationError):
            AnnotationCreate(**annotation_data)
    
    def test_invalid_labels(self):
        """Test invalid labels validation."""
        annotation_data = {
            "session_id": "S1",
            "turn_id": 1,
            "labels": ["INVALID_LABEL"],
            "confidence": 0.8,
            "rationale": "Test rationale"
        }
        
        with pytest.raises(ValidationError):
            AnnotationCreate(**annotation_data)
    
    def test_empty_labels(self):
        """Test empty labels list."""
        annotation_data = {
            "session_id": "S1",
            "turn_id": 1,
            "labels": [],
            "confidence": 0.8,
            "rationale": "Test rationale"
        }
        
        annotation = AnnotationCreate(**annotation_data)
        assert annotation.labels == []
