"""Database CRUD operations."""

from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import func

from .models import Turn, Annotation
from .schemas import TurnCreate, AnnotationCreate


def create_turn(db: Session, turn: TurnCreate) -> Turn:
    """Create a new turn."""
    db_turn = Turn(**turn.dict())
    db.add(db_turn)
    db.commit()
    db.refresh(db_turn)
    return db_turn


def get_turn(db: Session, session_id: str, turn_id: int) -> Optional[Turn]:
    """Get a specific turn."""
    return db.query(Turn).filter(
        Turn.session_id == session_id,
        Turn.turn_id == turn_id
    ).first()


def get_turns_by_session(db: Session, session_id: str) -> List[Turn]:
    """Get all turns for a session."""
    return db.query(Turn).filter(Turn.session_id == session_id).order_by(Turn.turn_id).all()


def get_tutor_turns_by_session(db: Session, session_id: str) -> List[Turn]:
    """Get all tutor turns for a session."""
    return db.query(Turn).filter(
        Turn.session_id == session_id,
        Turn.speaker == "TUTOR"
    ).order_by(Turn.turn_id).all()


def get_unannotated_tutor_turns(db: Session, session_id: str) -> List[Turn]:
    """Get tutor turns that haven't been annotated yet."""
    # Get all tutor turns for the session
    tutor_turns = db.query(Turn).filter(
        Turn.session_id == session_id,
        Turn.speaker == "TUTOR"
    ).all()
    
    # Get all annotations for the session
    annotations = db.query(Annotation).filter(
        Annotation.session_id == session_id
    ).all()
    
    # Create a set of annotated turn IDs for efficient lookup
    annotated_turn_ids = {(a.session_id, a.turn_id) for a in annotations}
    
    # Filter out turns that have annotations
    unannotated_turns = [
        turn for turn in tutor_turns 
        if (turn.session_id, turn.turn_id) not in annotated_turn_ids
    ]
    
    return sorted(unannotated_turns, key=lambda x: x.turn_id)


def create_annotation(db: Session, annotation: AnnotationCreate) -> Annotation:
    """Create a new annotation."""
    db_annotation = Annotation(**annotation.dict())
    db.add(db_annotation)
    db.commit()
    db.refresh(db_annotation)
    return db_annotation


def get_annotation(db: Session, session_id: str, turn_id: int) -> Optional[Annotation]:
    """Get annotation for a specific turn."""
    return db.query(Annotation).filter(
        Annotation.session_id == session_id,
        Annotation.turn_id == turn_id
    ).first()


def get_annotations_by_session(db: Session, session_id: str) -> List[Annotation]:
    """Get all annotations for a session."""
    return db.query(Annotation).filter(
        Annotation.session_id == session_id
    ).order_by(Annotation.turn_id).all()


def get_turns_with_annotations(db: Session, session_id: str) -> List[Dict[str, Any]]:
    """Get turns with their annotations for a session."""
    result = db.query(
        Turn,
        Annotation
    ).outerjoin(
        Annotation,
        (Turn.session_id == Annotation.session_id) & 
        (Turn.turn_id == Annotation.turn_id)
    ).filter(
        Turn.session_id == session_id
    ).order_by(Turn.turn_id).all()
    
    turns_with_annotations = []
    for turn, annotation in result:
        turn_data = {
            "id": turn.id,
            "session_id": turn.session_id,
            "turn_id": turn.turn_id,
            "speaker": turn.speaker,
            "text": turn.text,
            "created_at": turn.created_at,
            "annotation": annotation
        }
        turns_with_annotations.append(turn_data)
    
    return turns_with_annotations


def get_session_analytics(db: Session, session_id: str) -> Dict[str, Any]:
    """Get analytics for a session."""
    # Basic counts
    total_turns = db.query(func.count(Turn.id)).filter(
        Turn.session_id == session_id
    ).scalar()
    
    tutor_turns = db.query(func.count(Turn.id)).filter(
        Turn.session_id == session_id,
        Turn.speaker == "TUTOR"
    ).scalar()
    
    student_turns = db.query(func.count(Turn.id)).filter(
        Turn.session_id == session_id,
        Turn.speaker == "STUDENT"
    ).scalar()
    
    annotated_turns = db.query(func.count(Annotation.id)).filter(
        Annotation.session_id == session_id
    ).scalar()
    
    # Label distribution
    annotations = db.query(Annotation).filter(
        Annotation.session_id == session_id
    ).all()
    
    label_distribution = {}
    for annotation in annotations:
        for label in annotation.labels:
            label_distribution[label] = label_distribution.get(label, 0) + 1
    
    # Average confidence
    avg_confidence = db.query(func.avg(Annotation.confidence)).filter(
        Annotation.session_id == session_id
    ).scalar() or 0.0
    
    # Top labels
    top_labels = sorted(
        label_distribution.items(),
        key=lambda x: x[1],
        reverse=True
    )[:3]
    top_label_names = [label for label, _ in top_labels]
    
    return {
        "session_id": session_id,
        "total_turns": total_turns,
        "tutor_turns": tutor_turns,
        "student_turns": student_turns,
        "annotated_turns": annotated_turns,
        "label_distribution": label_distribution,
        "average_confidence": round(avg_confidence, 3),
        "top_labels": top_label_names
    }


def get_all_sessions(db: Session) -> List[str]:
    """Get all session IDs."""
    sessions = db.query(Turn.session_id).distinct().all()
    return [session[0] for session in sessions]
