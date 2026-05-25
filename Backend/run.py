#!/usr/bin/env python
import subprocess
import sys
import os

def run_backend():
    """Run FastAPI backend"""
    print("Starting FastAPI backend...")
    subprocess.run([
        sys.executable, "-m", "uvicorn", "app.main:app",
        "--host", "0.0.0.0",
        "--port", "8000",
        "--reload"
    ])

def train_model():
    """Train the ML model"""
    print("Training sentiment analysis model...")
    subprocess.run([
        sys.executable, "app/ml/training/train_model.py"
    ])

if __name__ == "__main__":
    # Check if model exists
    if not os.path.exists("app/ml/model/sentiment_model.pkl"):
        print("Model not found. Training model first...")
        train_model()
    
    # Run backend
    run_backend()