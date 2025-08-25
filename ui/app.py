"""Streamlit UI for Tutor Transcript Annotator."""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import requests
import json
from typing import Dict, List, Any
import time

# Page configuration
st.set_page_config(
    page_title="Tutor Transcript Annotator",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

# API configuration
API_BASE_URL = "http://localhost:8000"


def make_api_request(endpoint: str, method: str = "GET", data: Dict = None, files: Dict = None):
    """Make API request with error handling."""
    try:
        url = f"{API_BASE_URL}{endpoint}"
        
        if method == "GET":
            response = requests.get(url)
        elif method == "POST":
            if files:
                response = requests.post(url, files=files)
            else:
                response = requests.post(url, json=data)
        else:
            raise ValueError(f"Unsupported method: {method}")
        
        response.raise_for_status()
        return response.json()
    
    except requests.exceptions.RequestException as e:
        st.error(f"API request failed: {e}")
        return None
    except Exception as e:
        st.error(f"Error: {e}")
        return None


def upload_page():
    """Upload page for transcript files."""
    st.header("📤 Upload Transcripts")
    st.write("Upload CSV or text files containing tutoring transcripts.")
    
    # File upload
    uploaded_file = st.file_uploader(
        "Choose a file",
        type=['csv', 'txt'],
        help="Upload a CSV file with columns: session_id, turn_id, speaker, text"
    )
    
    if uploaded_file is not None:
        st.write(f"**File:** {uploaded_file.name}")
        st.write(f"**Size:** {uploaded_file.size} bytes")
        
        # Show file preview
        if uploaded_file.name.endswith('.csv'):
            df = pd.read_csv(uploaded_file)
            st.write("**File Preview:**")
            st.dataframe(df.head(), use_container_width=True)
            uploaded_file.seek(0)  # Reset file pointer after reading for preview
        else:
            content = uploaded_file.read().decode('utf-8')
            st.write("**File Preview:**")
            st.text_area("Content", content[:500] + "..." if len(content) > 500 else content, height=200)
            uploaded_file.seek(0)  # Reset file pointer
        
        # Upload button
        if st.button("Upload Transcript", type="primary"):
            with st.spinner("Uploading transcript..."):
                files = {"file": uploaded_file}
                result = make_api_request("/transcripts/upload", method="POST", files=files)
                
                if result:
                    st.success(f"✅ {result['message']}")
                    st.json(result)


def annotate_page():
    """Annotation page for triggering LLM annotation."""
    st.header("🤖 Annotate Transcripts")
    st.write("Select a session and trigger LLM annotation for tutor utterances.")
    
    # Get available sessions
    sessions = make_api_request("/transcripts")
    
    if not sessions:
        st.warning("No sessions available. Please upload a transcript first.")
        return
    
    # Session selection
    selected_session = st.selectbox("Select Session", sessions)
    
    if selected_session:
        # Get annotation status
        status = make_api_request(f"/annotate/status/{selected_session}")
        
        if status:
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric("Total Tutor Turns", status["total_tutor_turns"])
            
            with col2:
                st.metric("Annotated Turns", status["annotated_turns"])
            
            with col3:
                st.metric("Unannotated Turns", status["unannotated_turns"])
            
            with col4:
                st.metric("Progress", f"{status['progress_percentage']}%")
            
            # Progress bar
            progress = status["annotated_turns"] / max(status["total_tutor_turns"], 1)
            st.progress(progress)
            
            # Annotation button
            if status["unannotated_turns"] > 0:
                if st.button("🚀 Start Annotation", type="primary"):
                    with st.spinner("Annotating transcript..."):
                        result = make_api_request(f"/annotate/{selected_session}", method="POST")
                        
                        if result:
                            st.success(f"✅ {result['message']}")
                            st.json(result)
                            st.rerun()  # Refresh the page
            else:
                st.success("✅ All tutor turns are already annotated!")


def explore_page():
    """Exploration page for viewing annotated transcripts."""
    st.header("🔍 Explore Transcripts")
    st.write("Browse annotated transcripts and view analytics.")
    
    # Get available sessions
    sessions = make_api_request("/transcripts")
    
    if not sessions:
        st.warning("No sessions available. Please upload a transcript first.")
        return
    
    # Session selection
    selected_session = st.selectbox("Select Session", sessions, key="explore_session")
    
    if selected_session:
        # Get transcript data
        transcript_data = make_api_request(f"/transcripts/{selected_session}")
        
        if transcript_data:
            # Convert to DataFrame for easier manipulation
            df_data = []
            for turn in transcript_data:
                row = {
                    "Turn ID": turn["turn_id"],
                    "Speaker": turn["speaker"],
                    "Text": turn["text"],
                    "Labels": ", ".join(turn["annotation"]["labels"]) if turn["annotation"] else "",
                    "Confidence": f"{turn['annotation']['confidence']:.2f}" if turn["annotation"] else "",
                    "Rationale": turn["annotation"]["rationale"] if turn["annotation"] else ""
                }
                df_data.append(row)
            
            df = pd.DataFrame(df_data)
            
            # Display transcript table
            st.subheader("📋 Transcript with Annotations")
            st.dataframe(df, use_container_width=True, height=400)
            
            # Analytics section
            st.subheader("📊 Analytics")
            
            # Filter annotations
            annotations = [turn for turn in transcript_data if turn["annotation"]]
            
            if annotations:
                # Label distribution
                label_counts = {}
                for annotation in annotations:
                    for label in annotation["annotation"]["labels"]:
                        label_counts[label] = label_counts.get(label, 0) + 1
                
                if label_counts:
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        st.write("**Label Distribution**")
                        fig = px.bar(
                            x=list(label_counts.keys()),
                            y=list(label_counts.values()),
                            title="Instructional Move Distribution"
                        )
                        st.plotly_chart(fig, use_container_width=True)
                    
                    with col2:
                        st.write("**Confidence Distribution**")
                        confidences = [a["annotation"]["confidence"] for a in annotations]
                        fig = px.histogram(
                            x=confidences,
                            title="Confidence Score Distribution",
                            nbins=10
                        )
                        st.plotly_chart(fig, use_container_width=True)
                
                # Summary statistics
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    avg_confidence = sum(a["annotation"]["confidence"] for a in annotations) / len(annotations)
                    st.metric("Average Confidence", f"{avg_confidence:.3f}")
                
                with col2:
                    total_turns = len(transcript_data)
                    tutor_turns = len([t for t in transcript_data if t["speaker"] == "TUTOR"])
                    st.metric("Tutor Turns", tutor_turns)
                
                with col3:
                    annotated_turns = len(annotations)
                    coverage = (annotated_turns / max(tutor_turns, 1)) * 100
                    st.metric("Annotation Coverage", f"{coverage:.1f}%")
                
                # Top labels
                if label_counts:
                    st.write("**Top Instructional Moves**")
                    top_labels = sorted(label_counts.items(), key=lambda x: x[1], reverse=True)[:5]
                    for label, count in top_labels:
                        st.write(f"• **{label}**: {count} occurrences")
            else:
                st.info("No annotations available for this session. Please run annotation first.")


def main():
    """Main application."""
    # Sidebar
    st.sidebar.title("🎓 Tutor Transcript Annotator")
    st.sidebar.write("LLM-powered annotation system for tutoring transcripts")
    
    # Navigation
    page = st.sidebar.selectbox(
        "Navigation",
        ["Upload", "Annotate", "Explore"]
    )
    
    # API status check
    with st.sidebar:
        st.write("---")
        st.write("**API Status**")
        
        if st.button("Check API"):
            health = make_api_request("/health")
            if health:
                st.success("✅ API is running")
            else:
                st.error("❌ API is not responding")
    
    # Page routing
    if page == "Upload":
        upload_page()
    elif page == "Annotate":
        annotate_page()
    elif page == "Explore":
        explore_page()


if __name__ == "__main__":
    main()
