"""Analytics service for generating insights from annotated transcripts."""

import logging
from typing import Dict, List, Any, Tuple
from collections import Counter, defaultdict
from datetime import datetime, timedelta

from ..models import Turn, Annotation

logger = logging.getLogger(__name__)


class TranscriptAnalytics:
    """Analytics service for transcript data."""
    
    @staticmethod
    def calculate_label_distribution(annotations: List[Annotation]) -> Dict[str, int]:
        """Calculate distribution of labels across annotations."""
        label_counts = Counter()
        
        for annotation in annotations:
            for label in annotation.labels:
                label_counts[label] += 1
        
        return dict(label_counts)
    
    @staticmethod
    def calculate_average_confidence(annotations: List[Annotation]) -> float:
        """Calculate average confidence score."""
        if not annotations:
            return 0.0
        
        total_confidence = sum(annotation.confidence for annotation in annotations)
        return round(total_confidence / len(annotations), 3)
    
    @staticmethod
    def get_top_labels(annotations: List[Annotation], top_n: int = 3) -> List[str]:
        """Get the most frequently used labels."""
        label_distribution = TranscriptAnalytics.calculate_label_distribution(annotations)
        sorted_labels = sorted(label_distribution.items(), key=lambda x: x[1], reverse=True)
        return [label for label, _ in sorted_labels[:top_n]]
    
    @staticmethod
    def calculate_tutor_student_ratio(turns: List[Turn]) -> float:
        """Calculate the ratio of tutor to student turns."""
        tutor_count = sum(1 for turn in turns if turn.speaker == "TUTOR")
        student_count = sum(1 for turn in turns if turn.speaker == "STUDENT")
        
        if student_count == 0:
            return 0.0
        
        return round(tutor_count / student_count, 2)
    
    @staticmethod
    def calculate_response_times(turns: List[Turn]) -> Dict[str, float]:
        """Calculate average response times (if timestamps are available)."""
        # This is a placeholder - would need actual timestamps in the data
        # For now, return estimated times based on turn sequence
        tutor_turns = [turn for turn in turns if turn.speaker == "TUTOR"]
        student_turns = [turn for turn in turns if turn.speaker == "STUDENT"]
        
        # Simple estimation: assume 30 seconds per turn on average
        avg_tutor_response = 30.0
        avg_student_response = 45.0  # Students typically take longer
        
        return {
            "avg_tutor_response_seconds": avg_tutor_response,
            "avg_student_response_seconds": avg_student_response
        }
    
    @staticmethod
    def analyze_instructional_patterns(annotations: List[Annotation]) -> Dict[str, Any]:
        """Analyze patterns in instructional moves."""
        if not annotations:
            return {}
        
        # Label co-occurrence analysis
        co_occurrence = defaultdict(int)
        for annotation in annotations:
            labels = annotation.labels
            for i in range(len(labels)):
                for j in range(i + 1, len(labels)):
                    pair = tuple(sorted([labels[i], labels[j]]))
                    co_occurrence[pair] += 1
        
        # Most common label combinations
        top_combinations = sorted(co_occurrence.items(), key=lambda x: x[1], reverse=True)[:5]
        
        # Confidence analysis
        high_confidence = [a for a in annotations if a.confidence >= 0.8]
        low_confidence = [a for a in annotations if a.confidence < 0.5]
        
        return {
            "total_annotations": len(annotations),
            "high_confidence_count": len(high_confidence),
            "low_confidence_count": len(low_confidence),
            "top_label_combinations": [
                {"labels": list(combo), "count": count}
                for combo, count in top_combinations
            ],
            "confidence_distribution": {
                "high": len(high_confidence),
                "medium": len(annotations) - len(high_confidence) - len(low_confidence),
                "low": len(low_confidence)
            }
        }
    
    @staticmethod
    def generate_session_summary(turns: List[Turn], annotations: List[Annotation]) -> Dict[str, Any]:
        """Generate comprehensive session summary."""
        if not turns:
            return {}
        
        session_id = turns[0].session_id if turns else "unknown"
        
        # Basic statistics
        total_turns = len(turns)
        tutor_turns = len([t for t in turns if t.speaker == "TUTOR"])
        student_turns = len([t for t in turns if t.speaker == "STUDENT"])
        annotated_turns = len(annotations)
        
        # Analytics
        label_distribution = TranscriptAnalytics.calculate_label_distribution(annotations)
        avg_confidence = TranscriptAnalytics.calculate_average_confidence(annotations)
        top_labels = TranscriptAnalytics.get_top_labels(annotations)
        tutor_student_ratio = TranscriptAnalytics.calculate_tutor_student_ratio(turns)
        response_times = TranscriptAnalytics.calculate_response_times(turns)
        patterns = TranscriptAnalytics.analyze_instructional_patterns(annotations)
        
        return {
            "session_id": session_id,
            "basic_stats": {
                "total_turns": total_turns,
                "tutor_turns": tutor_turns,
                "student_turns": student_turns,
                "annotated_turns": annotated_turns,
                "annotation_coverage": round(annotated_turns / max(tutor_turns, 1) * 100, 1)
            },
            "label_analysis": {
                "distribution": label_distribution,
                "top_labels": top_labels,
                "average_confidence": avg_confidence
            },
            "interaction_analysis": {
                "tutor_student_ratio": tutor_student_ratio,
                "response_times": response_times
            },
            "patterns": patterns
        }
    
    @staticmethod
    def compare_sessions(session_summaries: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Compare multiple sessions."""
        if not session_summaries:
            return {}
        
        # Aggregate statistics across sessions
        total_sessions = len(session_summaries)
        total_turns = sum(s["basic_stats"]["total_turns"] for s in session_summaries)
        total_annotations = sum(s["basic_stats"]["annotated_turns"] for s in session_summaries)
        
        # Average metrics
        avg_tutor_student_ratio = sum(
            s["interaction_analysis"]["tutor_student_ratio"] 
            for s in session_summaries
        ) / total_sessions
        
        avg_confidence = sum(
            s["label_analysis"]["average_confidence"] 
            for s in session_summaries
        ) / total_sessions
        
        # Most common labels across all sessions
        all_labels = []
        for summary in session_summaries:
            all_labels.extend(summary["label_analysis"]["distribution"].keys())
        
        global_label_distribution = Counter(all_labels)
        global_top_labels = [label for label, _ in global_label_distribution.most_common(5)]
        
        return {
            "comparison_summary": {
                "total_sessions": total_sessions,
                "total_turns": total_turns,
                "total_annotations": total_annotations,
                "avg_tutor_student_ratio": round(avg_tutor_student_ratio, 2),
                "avg_confidence": round(avg_confidence, 3)
            },
            "global_label_distribution": dict(global_label_distribution),
            "global_top_labels": global_top_labels,
            "session_details": session_summaries
        }
