# Use an official Python runtime as a parent image
FROM python:3.12.9-slim

# Set the working directory in the container
WORKDIR /app

# Copy the current directory contents into the container at /app
COPY . /app

# Install system dependencies for downloading model files
RUN apt-get update && apt-get install -y \
    unzip \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Upgrade pip to the latest version
RUN pip install --upgrade pip

# Install any needed packages specified in requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

# Install gdown for Google Drive downloads
RUN pip install --no-cache-dir gdown

# Download spaCy models
RUN python -m spacy download en_core_web_lg && \
    python -m spacy download de_core_news_lg

# Download NLTK data
RUN python -m nltk.downloader stopwords punkt punkt_tab

# Download AI model dependencies from Google Drive
# Contact: velazquez.jfp@gmail.com or javier.bosenet@hotmail.com for issues
COPY download_dependencies.sh /app/download_dependencies.sh
RUN sed -i 's/\r$//' /app/download_dependencies.sh && \
    chmod +x /app/download_dependencies.sh && \
    echo "🚀 Downloading AI model dependencies..." && \
    /app/download_dependencies.sh && \
    echo "✅ Dependencies downloaded successfully!" && \
    rm -f /app/download_dependencies.sh

# Make port 80 available to the world outside this container
EXPOSE 80

# Define the command to run your application
# uvicorn with specified host and port
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "80"]

