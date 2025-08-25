FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Create logs directory
RUN mkdir -p logs

# Expose ports
EXPOSE 8000 8501

# Create startup script
RUN echo '#!/bin/bash\n\
echo "Starting Tutor Transcript Annotator..."\n\
echo "Starting FastAPI server on port 8000..."\n\
uvicorn src.app:app --host 0.0.0.0 --port 8000 &\n\
echo "Starting Streamlit UI on port 8501..."\n\
streamlit run ui/app.py --server.port 8501 --server.address 0.0.0.0 --server.headless true &\n\
wait' > /app/start.sh && chmod +x /app/start.sh

# Run both services
CMD ["/app/start.sh"]
