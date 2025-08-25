"""Ollama API annotator service for tutoring transcripts."""

import json
import logging
import requests
from typing import List, Dict, Any, Optional

from ..config import settings
from ..utils.json_guard import parse_llm_response, log_failed_utterance, repair_json_response, validate_annotation_json
from ..utils.batching import batch_process_with_rate_limit
from ..models import Turn

logger = logging.getLogger(__name__)


class OllamaAnnotator:
    """Ollama API client for annotating tutor utterances."""
    
    def __init__(self):
        """Initialize Ollama client."""
        self.base_url = settings.OLLAMA_BASE_URL
        self.model = settings.OLLAMA_MODEL
        self.temperature = settings.TEMPERATURE
        
        # System prompt with few-shot examples
        self.system_prompt = """You are an expert educational researcher annotating tutoring dialogues for instructional moves. Your task is to analyze tutor utterances and assign appropriate instructional move labels.

VALID LABELS:
- HINT: Providing a clue or suggestion without giving the answer
- PROMPT: Asking the student to respond or continue
- EXPLAIN: Providing explanation or clarification
- CHECK_FOR_UNDERSTANDING: Verifying if the student comprehends
- FEEDBACK_POSITIVE: Positive reinforcement or praise
- FEEDBACK_CORRECTIVE: Correcting errors or misconceptions
- METACOGNITIVE_PROMPT: Encouraging reflection on thinking process
- QUESTION_SCAFFOLDING: Breaking down complex questions into simpler parts
- ERROR_DIAGNOSIS: Identifying and analyzing student errors

FEW-SHOT EXAMPLES:

Example 1:
Tutor: "What do you think the next step should be?"
Labels: ["PROMPT", "CHECK_FOR_UNDERSTANDING"]
Confidence: 0.85
Rationale: "Tutor asks student to think about next steps and checks understanding"

Example 2:
Tutor: "Remember, when you see a fraction, you can think of it as division."
Labels: ["EXPLAIN", "HINT"]
Confidence: 0.90
Rationale: "Tutor explains the concept of fractions and provides a helpful hint"

INSTRUCTIONS:
- Only annotate TUTOR utterances (speaker == "TUTOR")
- Assign multiple labels when appropriate
- Provide confidence score between 0.0 and 1.0
- Write brief rationale explaining your labeling
- Return ONLY valid JSON matching the schema below

OUTPUT SCHEMA:
{
  "session_id": "string",
  "turn_id": integer,
  "labels": ["string"],
  "confidence": float (0.0-1.0),
  "rationale": "string"
}"""

    def _create_prompt(self, utterances: List[Turn]) -> str:
        """Create prompt for batch of utterances."""
        prompt = self.system_prompt + "\n\nANNOTATE THE FOLLOWING TUTOR UTTERANCES:\n\n"
        
        for turn in utterances:
            prompt += f"Session: {turn.session_id}, Turn: {turn.turn_id}, Speaker: {turn.speaker}\n"
            prompt += f"Text: {turn.text}\n"
            prompt += "---\n"
        
        prompt += "\nReturn a JSON array with one annotation per tutor utterance:"
        return prompt

    def _call_ollama_api(self, prompt: str) -> Optional[str]:
        """Call Ollama API and return response."""
        try:
            url = f"{self.base_url}/api/generate"
            payload = {
                "model": self.model,
                "prompt": prompt,
                "stream": False,
                "options": {
                    "temperature": self.temperature,
                    "num_predict": 2048
                }
            }
            
            response = requests.post(url, json=payload, timeout=30)
            response.raise_for_status()
            
            result = response.json()
            return result.get("response", "").strip()
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Error calling Ollama API: {e}")
            return None
        except Exception as e:
            logger.error(f"Unexpected error calling Ollama API: {e}")
            return None

    def _annotate_batch(self, utterances: List[Turn]) -> List[Dict[str, Any]]:
        """Annotate a batch of utterances using Ollama API."""
        if not utterances:
            return []
        
        # Filter to only tutor utterances
        tutor_utterances = [u for u in utterances if u.speaker == "TUTOR"]
        if not tutor_utterances:
            return []
        
        try:
            prompt = self._create_prompt(tutor_utterances)
            
            response_text = self._call_ollama_api(prompt)
            if not response_text:
                logger.error("No response from Ollama API")
                return []
            
            logger.debug(f"Ollama response: {response_text[:200]}...")
            
            # Try to parse as JSON array
            try:
                # First try to repair and parse the response
                repaired_json = repair_json_response(response_text)
                if repaired_json:
                    annotations_data = json.loads(repaired_json)
                else:
                    annotations_data = json.loads(response_text)
                
                logger.debug(f"Parsed annotations_data type: {type(annotations_data)}")
                
                if isinstance(annotations_data, list):
                    results = []
                    for i, annotation_data in enumerate(annotations_data):
                        if validate_annotation_json(annotation_data):
                            results.append(annotation_data)
                        else:
                            # Use the corresponding utterance for logging
                            utterance_index = min(i, len(tutor_utterances) - 1)
                            log_failed_utterance(
                                tutor_utterances[utterance_index].session_id,
                                tutor_utterances[utterance_index].turn_id,
                                response_text,
                                "Failed to validate annotation"
                            )
                    return results
                else:
                    # Try parsing as single annotation
                    # Ensure the annotation has the correct session_id and turn_id
                    if isinstance(annotations_data, dict):
                        annotations_data["session_id"] = tutor_utterances[0].session_id
                        annotations_data["turn_id"] = tutor_utterances[0].turn_id
                        
                    if validate_annotation_json(annotations_data):
                        return [annotations_data]
                    else:
                        log_failed_utterance(
                            tutor_utterances[0].session_id,
                            tutor_utterances[0].turn_id,
                            response_text,
                            "Failed to validate single annotation"
                        )
                        return []
                    
            except json.JSONDecodeError:
                # Try to extract JSON from response using parse_llm_response
                parsed = parse_llm_response(response_text)
                if parsed:
                    # parse_llm_response returns a single annotation dict
                    return [parsed]
                else:
                    return []
            except Exception as e:
                logger.error(f"Error parsing response: {e}")
                return []
                
        except Exception as e:
            logger.error(f"Error in annotation batch: {e}")
            for utterance in tutor_utterances:
                log_failed_utterance(
                    utterance.session_id,
                    utterance.turn_id,
                    f"Processing Error: {e}",
                    str(e)
                )
            return []

    def annotate_session(self, utterances: List[Turn]) -> List[Dict[str, Any]]:
        """Annotate all tutor utterances in a session."""
        if not utterances:
            return []
        
        logger.info(f"Annotating {len(utterances)} utterances for session {utterances[0].session_id}")
        
        # Process in batches with rate limiting
        results = batch_process_with_rate_limit(
            items=utterances,
            process_func=self._annotate_batch,
            batch_size=settings.MAX_BATCH_SIZE,
            calls_per_second=2.0,  # Conservative rate limit for local model
            max_retries=settings.MAX_RETRIES
        )
        
        # Flatten results
        all_annotations = []
        for batch_result in results:
            if batch_result:
                if isinstance(batch_result, list):
                    all_annotations.extend(batch_result)
                else:
                    # If it's a single annotation (dict), append it
                    all_annotations.append(batch_result)
        
        logger.info(f"Successfully annotated {len(all_annotations)} utterances")
        return all_annotations

    def validate_labels(self, labels: List[str]) -> List[str]:
        """Validate and filter labels to only include valid ones."""
        valid_labels = []
        for label in labels:
            if label in settings.VALID_LABELS:
                valid_labels.append(label)
            else:
                logger.warning(f"Invalid label '{label}' will be ignored")
        
        return valid_labels
