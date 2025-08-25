"""JSON validation and repair utilities for LLM responses."""

import json
import logging
from typing import Dict, List, Any, Optional

logger = logging.getLogger(__name__)


def validate_annotation_json(data: Dict[str, Any]) -> bool:
    """Validate annotation JSON structure."""
    required_fields = ["session_id", "turn_id", "labels", "confidence", "rationale"]
    
    # Check required fields
    for field in required_fields:
        if field not in data:
            logger.warning(f"Missing required field: {field}")
            return False
    
    # Validate types
    if not isinstance(data["session_id"], str):
        logger.warning("session_id must be a string")
        return False
    
    if not isinstance(data["turn_id"], int):
        logger.warning("turn_id must be an integer")
        return False
    
    if not isinstance(data["labels"], list):
        logger.warning("labels must be a list")
        return False
    
    if not isinstance(data["confidence"], (int, float)):
        logger.warning("confidence must be a number")
        return False
    
    if not isinstance(data["rationale"], str):
        logger.warning("rationale must be a string")
        return False
    
    # Validate confidence range
    if not (0.0 <= data["confidence"] <= 1.0):
        logger.warning("confidence must be between 0.0 and 1.0")
        return False
    
    # Validate labels are strings
    if not all(isinstance(label, str) for label in data["labels"]):
        logger.warning("all labels must be strings")
        return False
    
    return True


def repair_json_response(response_text: str) -> Optional[str]:
    """Attempt to repair malformed JSON response."""
    import re
    
    # First, try to extract JSON array or object from the response
    # Look for JSON array pattern - use greedy matching to get the full array
    array_match = re.search(r'\[.*\]', response_text, re.DOTALL)
    if array_match:
        json_text = array_match.group(0)
        try:
            parsed = json.loads(json_text)
            # If this is just a list of strings (labels), it's not a valid annotation
            if isinstance(parsed, list) and all(isinstance(item, str) for item in parsed):
                # Skip this - it's just labels, not a full annotation
                pass
            else:
                # This is a valid JSON array, return it
                return json_text
        except json.JSONDecodeError:
            pass
    
    # Look for JSON object pattern
    object_match = re.search(r'\{.*?\}', response_text, re.DOTALL)
    if object_match:
        json_text = object_match.group(0)
        try:
            parsed = json.loads(json_text)
            # If this is a single annotation object, wrap it in an array
            if isinstance(parsed, dict) and "session_id" in parsed:
                return f"[{json_text}]"
            return json_text
        except json.JSONDecodeError:
            pass
    
    # If regex extraction didn't work, try common repair patterns
    repairs = [
        # Remove markdown code blocks
        (r'```json\s*', ''),
        (r'```\s*$', ''),
        
        # Fix trailing commas
        (r',\s*}', '}'),
        (r',\s*]', ']'),
        
        # Fix missing quotes around keys
        (r'(\w+):', r'"\1":'),
        
        # Fix single quotes to double quotes
        (r"'([^']*)'", r'"\1"'),
        
        # Remove common prefixes
        (r'Here is the annotated JSON array:\s*', ''),
        (r'Here is the annotation:\s*', ''),
        (r'Here is the JSON:\s*', ''),
    ]
    
    repaired = response_text.strip()
    
    for pattern, replacement in repairs:
        repaired = re.sub(pattern, replacement, repaired)
    
    # Try to parse the repaired JSON
    try:
        json.loads(repaired)
        return repaired
    except json.JSONDecodeError:
        logger.warning("Could not repair JSON response")
        return None


def parse_llm_response(response_text: str) -> Optional[Dict[str, Any]]:
    """Parse and validate LLM response."""
    # First, try to parse as-is
    try:
        data = json.loads(response_text.strip())
        if validate_annotation_json(data):
            return data
    except json.JSONDecodeError:
        pass
    
    # Try to repair the JSON
    repaired_json = repair_json_response(response_text)
    if repaired_json:
        try:
            data = json.loads(repaired_json)
            if validate_annotation_json(data):
                logger.info("Successfully repaired JSON response")
                return data
        except json.JSONDecodeError:
            pass
    
    # Log the failed response for debugging
    logger.error(f"Failed to parse LLM response: {response_text[:200]}...")
    return None


def log_failed_utterance(session_id: str, turn_id: int, response_text: str, error: str):
    """Log failed utterance for debugging."""
    import os
    from datetime import datetime
    
    log_entry = {
        "timestamp": datetime.now().isoformat(),
        "session_id": session_id,
        "turn_id": turn_id,
        "response": response_text,
        "error": error
    }
    
    log_file = "logs/failed_utterances.jsonl"
    os.makedirs("logs", exist_ok=True)
    
    with open(log_file, "a", encoding="utf-8") as f:
        f.write(json.dumps(log_entry) + "\n")
