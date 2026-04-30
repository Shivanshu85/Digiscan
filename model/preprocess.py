"""
Data preprocessing utilities for MNIST digit recognition.
Handles normalization, reshaping, and image augmentation.
"""

import numpy as np
from PIL import Image
import io


def normalize_image(image_array):
    """
    Normalize pixel values to [0, 1] range.
    
    Args:
        image_array: numpy array with pixel values
        
    Returns:
        Normalized numpy array
    """
    return image_array.astype('float32') / 255.0


def reshape_image(image_array, target_shape=(28, 28, 1)):
    """
    Reshape image to model input shape.
    
    Args:
        image_array: 2D numpy array
        target_shape: tuple (height, width, channels)
        
    Returns:
        Reshaped numpy array
    """
    if len(image_array.shape) == 2:
        # Add channel dimension for grayscale
        image_array = np.expand_dims(image_array, axis=-1)
    
    return image_array


def preprocess_uploaded_image(image_bytes):
    """
    Preprocess an uploaded image file for model prediction.
    - Convert to grayscale
    - Resize to 28x28
    - Normalize pixel values
    
    Args:
        image_bytes: bytes object from file upload
        
    Returns:
        Preprocessed numpy array of shape (1, 28, 28, 1)
        
    Raises:
        ValueError: If image cannot be processed
    """
    try:
        # Open image from bytes
        img = Image.open(io.BytesIO(image_bytes))
        
        # Convert to grayscale
        img = img.convert('L')
        
        # Resize to 28x28
        img = img.resize((28, 28), Image.Resampling.LANCZOS)
        
        # Convert to numpy array
        img_array = np.array(img)
        
        # Normalize
        img_array = normalize_image(img_array)
        
        # Reshape
        img_array = reshape_image(img_array)
        
        # Add batch dimension
        img_array = np.expand_dims(img_array, axis=0)
        
        return img_array
    
    except Exception as e:
        raise ValueError(f"Error preprocessing image: {str(e)}")


def preprocess_training_data(x_train, x_test):
    """
    Preprocess training and test data.
    
    Args:
        x_train: training images
        x_test: test images
        
    Returns:
        Tuple of (normalized_x_train, normalized_x_test)
    """
    # Normalize
    x_train = normalize_image(x_train)
    x_test = normalize_image(x_test)
    
    # Reshape
    x_train = reshape_image(x_train)
    x_test = reshape_image(x_test)
    
    return x_train, x_test
