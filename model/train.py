"""
Training script for MNIST digit recognition CNN.
Trains a Convolutional Neural Network on MNIST dataset and saves the model.

Model Architecture:
- Conv2D (32 filters, 3x3 kernel) -> ReLU -> MaxPool2D
- Conv2D (64 filters, 3x3 kernel) -> ReLU -> MaxPool2D
- Flatten -> Dense (128 units) -> ReLU -> Dropout(0.5)
- Dense (10 units) -> Softmax

Expected accuracy: ~97-98%
"""

import tensorflow as tf
from tensorflow import keras
from tensorflow.keras import layers, models
import numpy as np
import os
from preprocess import preprocess_training_data


def build_model(input_shape=(28, 28, 1)):
    """
    Build CNN model for digit recognition.
    
    Args:
        input_shape: Shape of input images (height, width, channels)
        
    Returns:
        Compiled keras model
    """
    model = models.Sequential([
        # First convolutional block
        layers.Conv2D(32, (3, 3), activation='relu', input_shape=input_shape),
        layers.MaxPooling2D((2, 2)),
        
        # Second convolutional block
        layers.Conv2D(64, (3, 3), activation='relu'),
        layers.MaxPooling2D((2, 2)),
        
        # Third convolutional block
        layers.Conv2D(64, (3, 3), activation='relu'),
        
        # Flatten and dense layers
        layers.Flatten(),
        layers.Dense(128, activation='relu'),
        layers.Dropout(0.5),
        layers.Dense(10, activation='softmax')  # 10 classes (0-9)
    ])
    
    return model


def compile_model(model):
    """
    Compile the model with appropriate loss and optimizer.
    
    Args:
        model: keras model
    """
    model.compile(
        optimizer='adam',
        loss='sparse_categorical_crossentropy',
        metrics=['accuracy']
    )


def train_model(model, x_train, y_train, x_test, y_test, epochs=10, batch_size=128):
    """
    Train the model.
    
    Args:
        model: keras model
        x_train: training images
        y_train: training labels
        x_test: test images
        y_test: test labels
        epochs: number of training epochs
        batch_size: batch size for training
        
    Returns:
        Training history
    """
    history = model.fit(
        x_train, y_train,
        epochs=epochs,
        batch_size=batch_size,
        validation_data=(x_test, y_test),
        verbose=1
    )
    
    return history


def evaluate_model(model, x_test, y_test):
    """
    Evaluate model on test set.
    
    Args:
        model: keras model
        x_test: test images
        y_test: test labels
        
    Returns:
        Tuple of (loss, accuracy)
    """
    loss, accuracy = model.evaluate(x_test, y_test, verbose=0)
    return loss, accuracy


def save_model(model, model_path='model.h5'):
    """
    Save trained model to file.
    
    Args:
        model: keras model
        model_path: path to save model
    """
    model.save(model_path)
    print(f"Model saved to {model_path}")


def main():
    """Main training pipeline."""
    print("=" * 60)
    print("MNIST Digit Recognizer - Model Training")
    print("=" * 60)
    
    # Set random seed for reproducibility
    np.random.seed(42)
    tf.random.set_seed(42)
    
    # Load MNIST dataset
    print("\n📥 Loading MNIST dataset...")
    (x_train, y_train), (x_test, y_test) = keras.datasets.mnist.load_data()
    print(f"   Training samples: {x_train.shape[0]}")
    print(f"   Test samples: {x_test.shape[0]}")
    
    # Preprocess data
    print("\n🔄 Preprocessing data...")
    x_train, x_test = preprocess_training_data(x_train, x_test)
    print(f"   Train shape after preprocessing: {x_train.shape}")
    print(f"   Test shape after preprocessing: {x_test.shape}")
    
    # Build model
    print("\n🏗️  Building CNN model...")
    model = build_model()
    compile_model(model)
    print("   Model built successfully!")
    print(f"   Total parameters: {model.count_params():,}")
    
    # Print model summary
    print("\n📊 Model Architecture:")
    model.summary()
    
    # Train model
    print("\n🚀 Training model...")
    history = train_model(
        model, x_train, y_train, x_test, y_test,
        epochs=10,
        batch_size=128
    )
    
    # Evaluate model
    print("\n📈 Evaluating model on test set...")
    loss, accuracy = evaluate_model(model, x_test, y_test)
    print(f"   Test Loss: {loss:.4f}")
    print(f"   Test Accuracy: {accuracy * 100:.2f}%")
    
    # Save model
    print("\n💾 Saving model...")
    model_dir = os.path.dirname(os.path.abspath(__file__))
    model_path = os.path.join(model_dir, 'model.h5')
    save_model(model, model_path)
    
    print("\n✅ Training complete!")
    print("=" * 60)


if __name__ == '__main__':
    main()
