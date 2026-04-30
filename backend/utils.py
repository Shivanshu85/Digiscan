"""
Utility functions for backend API.
Includes model loading, inference, and error handling.
"""

import tensorflow as tf
import numpy as np
from typing import Dict, Tuple, Optional, Set
import os


class ModelManager:
    """
    Singleton class to manage model loading and inference.
    Ensures model is loaded only once at startup.
    """
    
    _instance = None
    _model = None
    _model_loaded = False
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(ModelManager, cls).__new__(cls)
        return cls._instance
    
    def load_model(self, model_path: str) -> bool:
        """
        Load trained model from disk.
        
        Args:
            model_path: Path to model.h5 file
            
        Returns:
            True if successful, False otherwise
        """
        try:
            if not os.path.exists(model_path):
                raise FileNotFoundError(f"Model file not found: {model_path}")
            
            self._model = tf.keras.models.load_model(model_path)
            self._model_loaded = True
            print(f"✅ Model loaded successfully from {model_path}")
            return True
        
        except Exception as e:
            print(f"❌ Error loading model: {str(e)}")
            self._model_loaded = False
            return False
    
    def is_loaded(self) -> bool:
        """Check if model is loaded."""
        return self._model_loaded
    
    def get_model(self):
        """Get loaded model instance."""
        if not self._model_loaded:
            raise RuntimeError("Model not loaded. Call load_model() first.")
        return self._model


def preprocess_image_bytes(image_bytes: bytes) -> np.ndarray:
    """
    Preprocess uploaded image bytes to model input format.
    - Convert to grayscale
    - Resize to 28x28
    - Normalize to [0, 1]
    
    Args:
        image_bytes: Raw image bytes from upload
        
    Returns:
        Preprocessed numpy array of shape (1, 28, 28, 1)
        
    Raises:
        ValueError: If image cannot be processed
    """
    try:
        from PIL import Image
        import io
        
        # Open image from bytes
        img = Image.open(io.BytesIO(image_bytes))
        
        # Convert to grayscale
        img = img.convert('L')
        
        # Invert colors if needed (drawing canvas convention)
        img_array = np.array(img)
        
        # If image is mostly white (typical for uploaded), we may want to invert
        # But we'll keep it as-is since MNIST is black digits on white background
        
        # Resize to 28x28
        img = img.resize((28, 28), Image.Resampling.LANCZOS)
        
        # Convert to numpy array
        img_array = np.array(img)
        
        # Normalize to [0, 1]
        img_array = img_array.astype('float32') / 255.0
        
        # Add channel dimension
        img_array = np.expand_dims(img_array, axis=-1)
        
        # Add batch dimension
        img_array = np.expand_dims(img_array, axis=0)
        
        return img_array
    
    except Exception as e:
        raise ValueError(f"Error preprocessing image: {str(e)}")


def predict_digit(image_bytes: bytes) -> Dict[str, any]:
    """
    Predict digit from image bytes.
    
    Args:
        image_bytes: Raw image bytes from upload
        
    Returns:
        Dict with keys:
            - 'digit': Predicted digit (0-9)
            - 'confidence': Confidence score (0-1)
            - 'probabilities': Dict of digit -> probability for all classes
            
    Raises:
        ValueError: If inference fails
    """
    try:
        # Preprocess image
        image_array = preprocess_image_bytes(image_bytes)
        
        # Get model
        manager = ModelManager()
        if not manager.is_loaded():
            raise RuntimeError("Model not loaded")
        
        model = manager.get_model()
        
        if model is None:
            raise RuntimeError("Model is not loaded")
        
        # Make prediction
        predictions = model.predict(image_array, verbose=0)
        
        # Extract results
        pred_probabilities = predictions[0]
        predicted_digit = int(np.argmax(pred_probabilities))
        confidence = float(pred_probabilities[predicted_digit])
        
        # Create probability dictionary
        probabilities = {
            int(digit): float(prob)
            for digit, prob in enumerate(pred_probabilities)
        }
        
        return {
            'digit': predicted_digit,
            'confidence': confidence,
            'probabilities': probabilities
        }
    
    except Exception as e:
        raise ValueError(f"Prediction error: {str(e)}")


def validate_image_file(filename: str, allowed_extensions: Optional[Set[str]] = None) -> bool:
    """
    Validate uploaded image file.
    
    Args:
        filename: Name of uploaded file
        allowed_extensions: Set of allowed file extensions
        
    Returns:
        True if valid, False otherwise
    """
    if allowed_extensions is None:
        allowed_extensions = {'png', 'jpg', 'jpeg', 'gif', 'bmp'}
    
    # Handle files without extensions (e.g., browser canvas blobs)
    if '.' not in filename:
        # If no extension, accept it (assume it's valid via content-type check later)
        return True
    
    ext = filename.rsplit('.', 1)[1].lower()
    return ext in allowed_extensions
