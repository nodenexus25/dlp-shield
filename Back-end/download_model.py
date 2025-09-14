#!/usr/bin/env python3
"""
Script to pre-download the Hugging Face model for offline use.
Run this script when you have internet connectivity to cache the model locally.
"""

import os
import sys
from pathlib import Path
from transformers import pipeline
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def download_model(model_name="distilbert-base-uncased-finetuned-sst-2-english"):
    """Download and cache the model for offline use."""
    cache_dir = Path("models")
    cache_dir.mkdir(exist_ok=True)
    
    try:
        logger.info(f"Downloading model: {model_name}")
        
        # Download the model
        classifier = pipeline(
            "text-classification",
            model=model_name,
            cache_dir=str(cache_dir)
        )
        
        # Save model locally
        model_path = cache_dir / model_name
        classifier.save_pretrained(str(model_path))
        
        logger.info(f"Model successfully downloaded and saved to: {model_path}")
        logger.info("You can now run the application offline!")
        
    except Exception as e:
        logger.error(f"Failed to download model: {e}")
        logger.error("Please check your internet connection and try again.")
        return False
        
    return True

if __name__ == "__main__":
    model_name = sys.argv[1] if len(sys.argv) > 1 else "distilbert-base-uncased-finetuned-sst-2-english"
    success = download_model(model_name)
    sys.exit(0 if success else 1)
