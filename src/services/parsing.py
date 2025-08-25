"""Parsing service for transcript file uploads."""

import csv
import io
import logging
from typing import List, Dict, Any
import pandas as pd

from ..models import Turn
from ..schemas import TurnCreate

logger = logging.getLogger(__name__)


def parse_csv(content: str) -> List[TurnCreate]:
    """Parse CSV content into TurnCreate objects."""
    try:
        # Read CSV from string
        df = pd.read_csv(io.StringIO(content))
        
        # Validate required columns
        required_columns = ['session_id', 'turn_id', 'speaker', 'text']
        missing_columns = [col for col in required_columns if col not in df.columns]
        
        if missing_columns:
            raise ValueError(f"Missing required columns: {missing_columns}")
        
        # Convert to TurnCreate objects
        turns = []
        for _, row in df.iterrows():
            try:
                turn = TurnCreate(
                    session_id=str(row['session_id']),
                    turn_id=int(row['turn_id']),
                    speaker=str(row['speaker']).upper(),
                    text=str(row['text'])
                )
                turns.append(turn)
            except (ValueError, KeyError) as e:
                logger.warning(f"Skipping invalid row: {row}, error: {e}")
                continue
        
        logger.info(f"Successfully parsed {len(turns)} turns from CSV")
        return turns
        
    except Exception as e:
        logger.error(f"Error parsing CSV: {e}")
        raise ValueError(f"Failed to parse CSV: {e}")


def parse_text(content: str) -> List[TurnCreate]:
    """Parse plain text content into TurnCreate objects."""
    try:
        lines = content.strip().split('\n')
        turns = []
        session_id = "S1"  # Default session ID for text files
        turn_id = 1
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            # Try to parse different text formats
            if ':' in line:
                # Format: "Speaker: Text"
                parts = line.split(':', 1)
                if len(parts) == 2:
                    speaker = parts[0].strip().upper()
                    text = parts[1].strip()
                    
                    if speaker in ['TUTOR', 'STUDENT']:
                        turn = TurnCreate(
                            session_id=session_id,
                            turn_id=turn_id,
                            speaker=speaker,
                            text=text
                        )
                        turns.append(turn)
                        turn_id += 1
                    else:
                        logger.warning(f"Unknown speaker: {speaker}")
            else:
                # Assume it's a student response if no speaker specified
                turn = TurnCreate(
                    session_id=session_id,
                    turn_id=turn_id,
                    speaker="STUDENT",
                    text=line
                )
                turns.append(turn)
                turn_id += 1
        
        logger.info(f"Successfully parsed {len(turns)} turns from text")
        return turns
        
    except Exception as e:
        logger.error(f"Error parsing text: {e}")
        raise ValueError(f"Failed to parse text: {e}")


def parse_file_content(content: str, filename: str) -> List[TurnCreate]:
    """Parse file content based on file extension."""
    if filename.lower().endswith('.csv'):
        return parse_csv(content)
    elif filename.lower().endswith(('.txt', '.text')):
        return parse_text(content)
    else:
        raise ValueError(f"Unsupported file type: {filename}")


def validate_turns(turns: List[TurnCreate]) -> List[TurnCreate]:
    """Validate and clean turn data."""
    valid_turns = []
    
    for turn in turns:
        # Basic validation
        if not turn.session_id or not turn.text:
            logger.warning(f"Skipping turn with missing data: {turn}")
            continue
        
        if turn.speaker not in ['TUTOR', 'STUDENT']:
            logger.warning(f"Skipping turn with invalid speaker: {turn.speaker}")
            continue
        
        # Clean text
        turn.text = turn.text.strip()
        if not turn.text:
            logger.warning(f"Skipping turn with empty text")
            continue
        
        valid_turns.append(turn)
    
    return valid_turns


def get_session_ids(turns: List[TurnCreate]) -> List[str]:
    """Extract unique session IDs from turns."""
    return list(set(turn.session_id for turn in turns))


def create_sample_csv() -> str:
    """Create a sample CSV for testing."""
    sample_data = [
        ['session_id', 'turn_id', 'speaker', 'text'],
        ['S1', 1, 'TUTOR', 'Hello! How are you doing with the math problem?'],
        ['S1', 2, 'STUDENT', 'I\'m stuck on this fraction problem.'],
        ['S1', 3, 'TUTOR', 'Let\'s break it down step by step. What do you see?'],
        ['S1', 4, 'STUDENT', 'I see 3/4 divided by 1/2.'],
        ['S1', 5, 'TUTOR', 'Great! Remember, when dividing fractions, you flip the second one and multiply.'],
        ['S1', 6, 'STUDENT', 'So it becomes 3/4 times 2/1?'],
        ['S1', 7, 'TUTOR', 'Exactly! Now what\'s 3/4 times 2/1?'],
        ['S1', 8, 'STUDENT', '6/4?'],
        ['S1', 9, 'TUTOR', 'Good! Can you simplify 6/4?'],
        ['S1', 10, 'STUDENT', '3/2?'],
        ['S1', 11, 'TUTOR', 'Perfect! You got it!'],
    ]
    
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerows(sample_data)
    return output.getvalue()
