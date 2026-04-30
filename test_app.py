#!/usr/bin/env python3
"""
Testing script for Handwritten Digit Recognizer.
Tests model training, preprocessing, and inference capabilities.
"""

import os
import sys
from pathlib import Path


def test_imports():
    """Test that all required modules can be imported."""
    print("\n🧪 Testing imports...")
    
    try:
        import tensorflow as tf
        print(f"   ✅ TensorFlow {tf.__version__}")
    except ImportError:
        print("   ❌ TensorFlow not found")
        return False
    
    try:
        import numpy as np
        print(f"   ✅ NumPy {np.__version__}")
    except ImportError:
        print("   ❌ NumPy not found")
        return False
    
    try:
        from PIL import Image
        print("   ✅ Pillow")
    except ImportError:
        print("   ❌ Pillow not found")
        return False
    
    try:
        import fastapi
        print(f"   ✅ FastAPI {fastapi.__version__}")
    except ImportError:
        print("   ❌ FastAPI not found")
        return False
    
    try:
        import uvicorn
        print(f"   ✅ Uvicorn {uvicorn.__version__}")
    except ImportError:
        print("   ❌ Uvicorn not found")
        return False
    
    return True


def test_model_loading():
    """Test model loading."""
    print("\n🧪 Testing model loading...")
    
    sys.path.insert(0, str(Path(__file__).parent))
    
    try:
        from backend.utils import ModelManager
        
        manager = ModelManager()
        model_path = Path(__file__).parent / "model" / "model.h5"
        
        if not model_path.exists():
            print(f"   ⚠️  Model not found at {model_path}")
            print("   Run: python model/train.py")
            return False
        
        if manager.load_model(str(model_path)):
            print(f"   ✅ Model loaded successfully")
            model = manager.get_model()
            if model is not None:
                print(f"   ✅ Model parameters: {model.count_params():,}")
            return True
        else:
            print("   ❌ Failed to load model")
            return False
    
    except Exception as e:
        print(f"   ❌ Error: {e}")
        return False


def test_preprocessing():
    """Test image preprocessing."""
    print("\n🧪 Testing image preprocessing...")
    
    sys.path.insert(0, str(Path(__file__).parent))
    
    try:
        import numpy as np
        from PIL import Image
        import io
        from backend.utils import preprocess_image_bytes
        
        # Create test image (28x28 white image with small black dot)
        test_img = Image.new('RGB', (100, 100), color='white')
        test_img_bytes = io.BytesIO()
        test_img.save(test_img_bytes, format='PNG')
        test_img_bytes.seek(0)
        
        result = preprocess_image_bytes(test_img_bytes.getvalue())
        
        expected_shape = (1, 28, 28, 1)
        if result.shape == expected_shape:
            print(f"   ✅ Preprocessing output shape: {result.shape}")
            print(f"   ✅ Value range: [{result.min():.4f}, {result.max():.4f}]")
            return True
        else:
            print(f"   ❌ Expected shape {expected_shape}, got {result.shape}")
            return False
    
    except Exception as e:
        print(f"   ❌ Error: {e}")
        return False


def test_prediction():
    """Test prediction pipeline."""
    print("\n🧪 Testing prediction pipeline...")
    
    sys.path.insert(0, str(Path(__file__).parent))
    
    try:
        import numpy as np
        from PIL import Image
        import io
        from backend.utils import predict_digit, ModelManager
        
        # Check if model is loaded
        manager = ModelManager()
        model_path = Path(__file__).parent / "model" / "model.h5"
        
        if not manager.is_loaded():
            if not manager.load_model(str(model_path)):
                print("   ⚠️  Could not load model")
                return False
        
        # Create test image
        test_img = Image.new('RGB', (100, 100), color='white')
        test_img_bytes = io.BytesIO()
        test_img.save(test_img_bytes, format='PNG')
        test_img_bytes.seek(0)
        
        result = predict_digit(test_img_bytes.getvalue())
        
        print(f"   ✅ Prediction result:")
        print(f"      - Digit: {result['digit']}")
        print(f"      - Confidence: {result['confidence']:.4f}")
        print(f"      - Probabilities: {len(result['probabilities'])} classes")
        
        return True
    
    except Exception as e:
        print(f"   ❌ Error: {e}")
        return False


def test_api_structure():
    """Test API structure and endpoints."""
    print("\n🧪 Testing API structure...")
    
    sys.path.insert(0, str(Path(__file__).parent))
    
    try:
        from backend.main import app
        from fastapi.routing import APIRoute
        
        routes = []
        for route in app.routes:
            if isinstance(route, APIRoute) and hasattr(route, 'path'):
                routes.append(route.path)
        
        required_routes = ['/', '/health/', '/predict/']
        
        for route in required_routes:
            if route in routes:
                print(f"   ✅ Route {route} found")
            else:
                print(f"   ❌ Route {route} missing")
                return False
        
        return True
    
    except Exception as e:
        print(f"   ❌ Error: {e}")
        return False


def test_frontend_files():
    """Test frontend files exist."""
    print("\n🧪 Testing frontend files...")
    
    frontend_path = Path(__file__).parent / "frontend"
    required_files = [
        "index.html",
        "script.js",
        "style.css"
    ]
    
    for file in required_files:
        file_path = frontend_path / file
        if file_path.exists():
            size = file_path.stat().st_size
            print(f"   ✅ {file} ({size} bytes)")
        else:
            print(f"   ❌ {file} not found")
            return False
    
    return True


def main():
    """Run all tests."""
    print("=" * 60)
    print("  Handwritten Digit Recognizer - Test Suite")
    print("=" * 60)
    
    tests = [
        ("Imports", test_imports),
        ("Frontend Files", test_frontend_files),
        ("API Structure", test_api_structure),
        ("Model Loading", test_model_loading),
        ("Image Preprocessing", test_preprocessing),
        ("Prediction Pipeline", test_prediction),
    ]
    
    results = []
    
    for name, test_func in tests:
        try:
            result = test_func()
            results.append((name, result))
        except Exception as e:
            print(f"   ❌ Unexpected error: {e}")
            results.append((name, False))
    
    # Summary
    print("\n" + "=" * 60)
    print("  📊 Test Summary")
    print("=" * 60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status:8} - {name}")
    
    print()
    print(f"Result: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n✅ All tests passed! Application is ready.\n")
        return 0
    else:
        print(f"\n❌ {total - passed} test(s) failed. Please fix and try again.\n")
        return 1


if __name__ == "__main__":
    sys.exit(main())
