FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Install system deps
RUN apt-get update \
    && apt-get install -y --no-install-recommends build-essential gcc \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install
COPY requirements.txt ./
RUN pip install --upgrade pip && pip install -r requirements.txt

# Copy app
COPY . /app

# Expose port
EXPOSE 5000

# Use gunicorn to serve the Flask app
CMD ["gunicorn", "src.web_ui:app", "-b", "0.0.0.0:5000", "--workers", "2"]
