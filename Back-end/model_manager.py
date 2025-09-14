import os
import logging
from transformers import pipeline
from pathlib import Path

logger = logging.getLogger(__name__)

class ModelManager:
    """Manages model loading with offline support and error handling."""
    
    def __init__(self, model_name="distilbert-base-uncased-finetuned-sst-2-english"):
        self.model_name = model_name
        self.model_cache_dir = Path("models")
        self.model_cache_dir.mkdir(exist_ok=True)
        self.classifier = None
        
    def load_model(self, force_offline=False):
        """Load model with offline support and error handling."""
        try:
            # Try to load model from cache first
            if self.is_model_cached():
                logger.info(f"Loading cached model: {self.model_name}")
                self.classifier = pipeline(
                    "text-classification",
                    model=str(self.model_cache_dir / self.model_name),
                    tokenizer=str(self.model_cache_dir / self.model_name)
                )
                return self.classifier
                
            if force_offline:
                logger.warning("Offline mode enabled, but model not cached")
                return None
                
            # Try to download and cache the model
            logger.info(f"Downloading model: {self.model_name}")
            self.classifier = pipeline(
                "text-classification",
                model=self.model_name,
                cache_dir=str(self.model_cache_dir)
            )
            
            # Save model locally for offline use
            self.save_model_locally()
            return self.classifier
            
        except Exception as e:
            logger.error(f"Failed to load model: {e}")
            return None
            
    def is_model_cached(self):
        """Check if model is available locally."""
        model_path = self.model_cache_dir / self.model_name
        return model_path.exists() and any(model_path.iterdir())
        
    def save_model_locally(self):
        """Save the downloaded model locally for offline use."""
        try:
            if self.classifier:
                self.classifier.save_pretrained(str(self.model_cache_dir / self.model_name))
                logger.info("Model saved locally for offline use")
        except Exception as e:
            logger.error(f"Failed to save model locally: {e}")
            
    def get_fallback_classifier(self):
        """Return a simple rule-based classifier as fallback."""
        class FallbackClassifier:
            def __call__(self, text):
                # Simple rule-based classification
                negative_words = ['bad', 'terrible', 'awful', 'hate', 'disaster', 'critical']
                text_lower = text.lower()
                score = sum(1 for word in negative_words if word in text_lower)
                
                if score > 0:
                    return [{'label': 'NEGATIVE', 'score': 0.7}]
                else:
                    return [{'label': 'POSITIVE', 'score': 0.7}]
                    
        return FallbackClassifier()
