#!/usr/bin/env python3
"""Debug script to test annotation process step by step."""

import requests
import json
from src.services.annotator import OllamaAnnotator
from src.crud import get_unannotated_tutor_turns
from src.db import get_db

def test_ollama_annotator():
    """Test the OllamaAnnotator directly."""
    try:
        # Get unannotated turns
        db = next(get_db())
        unannotated_turns = get_unannotated_tutor_turns(db, "S1")
        print(f"📊 Found {len(unannotated_turns)} unannotated turns")
        
        if not unannotated_turns:
            print("❌ No unannotated turns found")
            return False
        
        # Show the first turn
        first_turn = unannotated_turns[0]
        print(f"📝 First turn: {first_turn.text}")
        
        # Test the annotator
        annotator = OllamaAnnotator()
        print(f"🤖 Using model: {annotator.model}")
        
        # Test with just one turn
        result = annotator._annotate_batch([first_turn])
        print(f"🔍 Annotation result: {result}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error in test: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_ollama_response_format():
    """Test if Ollama can generate the expected JSON format."""
    try:
        url = "http://localhost:11434/api/generate"
        
        # Create a simple prompt for annotation
        prompt = """You are an expert educational researcher annotating tutoring dialogues for instructional moves.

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

ANNOTATE THE FOLLOWING TUTOR UTTERANCE:

Session: S1, Turn: 1, Speaker: TUTOR
Text: Hello! How are you doing with the math problem?
---

Return a JSON array with one annotation:
[{
  "session_id": "S1",
  "turn_id": 1,
  "labels": ["PROMPT", "CHECK_FOR_UNDERSTANDING"],
  "confidence": 0.85,
  "rationale": "Tutor greets student and asks about their progress"
}]"""

        payload = {
            "model": "llama3.2:latest",
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": 0.2,
                "num_predict": 500
            }
        }
        
        response = requests.post(url, json=payload, timeout=60)
        
        if response.status_code == 200:
            result = response.json()
            print("✅ Ollama response received!")
            print(f"📝 Raw response: {result.get('response', '')[:500]}...")
            
            # Try to parse as JSON
            try:
                response_text = result.get('response', '').strip()
                parsed = json.loads(response_text)
                print(f"✅ JSON parsing successful: {parsed}")
                return True
            except json.JSONDecodeError as e:
                print(f"❌ JSON parsing failed: {e}")
                print(f"Response text: {response_text}")
                return False
        else:
            print(f"❌ Ollama API failed: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def main():
    """Main debug function."""
    print("🔍 Debugging Annotation Process...")
    print()
    
    # Test Ollama response format
    print("1. Testing Ollama JSON response format...")
    format_ok = test_ollama_response_format()
    
    if format_ok:
        print("\n2. Testing OllamaAnnotator directly...")
        annotator_ok = test_ollama_annotator()
        
        if annotator_ok:
            print("\n🎉 Debug tests completed!")
            return True
        else:
            print("\n❌ OllamaAnnotator test failed.")
            return False
    else:
        print("\n❌ Ollama response format test failed.")
        return False

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)
