"""Tests for JSON validation utilities."""

import pytest
from src.utils.json_guard import validate_annotation_json, repair_json_response, parse_llm_response


class TestValidateAnnotationJson:
    """Test JSON validation functions."""
    
    def test_valid_json(self):
        """Test valid annotation JSON."""
        valid_data = {
            "session_id": "S1",
            "turn_id": 1,
            "labels": ["HINT", "EXPLAIN"],
            "confidence": 0.85,
            "rationale": "Tutor provides a hint and explains the concept"
        }
        
        assert validate_annotation_json(valid_data) is True
    
    def test_missing_fields(self):
        """Test JSON with missing required fields."""
        invalid_data = {
            "session_id": "S1",
            "turn_id": 1,
            "labels": ["HINT"]
            # Missing confidence and rationale
        }
        
        assert validate_annotation_json(invalid_data) is False
    
    def test_invalid_types(self):
        """Test JSON with invalid data types."""
        invalid_data = {
            "session_id": 123,  # Should be string
            "turn_id": "1",     # Should be integer
            "labels": "HINT",   # Should be list
            "confidence": "0.8", # Should be float
            "rationale": 123    # Should be string
        }
        
        assert validate_annotation_json(invalid_data) is False
    
    def test_invalid_confidence_range(self):
        """Test confidence outside valid range."""
        invalid_data = {
            "session_id": "S1",
            "turn_id": 1,
            "labels": ["HINT"],
            "confidence": 1.5,  # > 1.0
            "rationale": "Test"
        }
        
        assert validate_annotation_json(invalid_data) is False
    
    def test_invalid_labels_type(self):
        """Test labels that are not strings."""
        invalid_data = {
            "session_id": "S1",
            "turn_id": 1,
            "labels": [123, "HINT"],  # Mixed types
            "confidence": 0.8,
            "rationale": "Test"
        }
        
        assert validate_annotation_json(invalid_data) is False


class TestRepairJsonResponse:
    """Test JSON repair functions."""
    
    def test_repair_markdown_blocks(self):
        """Test repairing JSON with markdown code blocks."""
        malformed_json = '```json\n{"session_id": "S1", "turn_id": 1, "labels": ["HINT"], "confidence": 0.8, "rationale": "Test"}\n```'
        
        repaired = repair_json_response(malformed_json)
        assert repaired is not None
        
        # Should be valid JSON
        import json
        data = json.loads(repaired)
        assert data["session_id"] == "S1"
    
    def test_repair_trailing_commas(self):
        """Test repairing JSON with trailing commas."""
        malformed_json = '{"session_id": "S1", "turn_id": 1, "labels": ["HINT"], "confidence": 0.8, "rationale": "Test",}'
        
        repaired = repair_json_response(malformed_json)
        assert repaired is not None
        
        import json
        data = json.loads(repaired)
        assert data["session_id"] == "S1"
    
    def test_repair_single_quotes(self):
        """Test repairing JSON with single quotes."""
        malformed_json = "{'session_id': 'S1', 'turn_id': 1, 'labels': ['HINT'], 'confidence': 0.8, 'rationale': 'Test'}"
        
        repaired = repair_json_response(malformed_json)
        assert repaired is not None
        
        import json
        data = json.loads(repaired)
        assert data["session_id"] == "S1"
    
    def test_cannot_repair(self):
        """Test JSON that cannot be repaired."""
        malformed_json = "This is not JSON at all"
        
        repaired = repair_json_response(malformed_json)
        assert repaired is None


class TestParseLlmResponse:
    """Test LLM response parsing."""
    
    def test_parse_valid_json(self):
        """Test parsing valid JSON response."""
        valid_json = '{"session_id": "S1", "turn_id": 1, "labels": ["HINT"], "confidence": 0.8, "rationale": "Test"}'
        
        result = parse_llm_response(valid_json)
        assert result is not None
        assert result["session_id"] == "S1"
        assert result["turn_id"] == 1
        assert result["labels"] == ["HINT"]
    
    def test_parse_repairable_json(self):
        """Test parsing JSON that needs repair."""
        repairable_json = '```json\n{"session_id": "S1", "turn_id": 1, "labels": ["HINT"], "confidence": 0.8, "rationale": "Test"}\n```'
        
        result = parse_llm_response(repairable_json)
        assert result is not None
        assert result["session_id"] == "S1"
    
    def test_parse_invalid_json(self):
        """Test parsing invalid JSON."""
        invalid_json = "This is not JSON"
        
        result = parse_llm_response(invalid_json)
        assert result is None
    
    def test_parse_invalid_schema(self):
        """Test parsing JSON with invalid schema."""
        invalid_schema = '{"session_id": "S1", "turn_id": 1}'  # Missing required fields
        
        result = parse_llm_response(invalid_schema)
        assert result is None
