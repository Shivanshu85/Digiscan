"""
FastAPI backend for digit recognition.
Provides REST API for image upload and digit prediction.
"""

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import JSONResponse
import os
import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from backend.utils import ModelManager, predict_digit, validate_image_file


# Initialize FastAPI app
app = FastAPI(
    title="Handwritten Digit Recognizer",
    description="API for predicting handwritten digits using CNN",
    version="1.0.0"
)

# Configure CORS (allow frontend to make requests)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify allowed origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount frontend static files
frontend_path = Path(__file__).parent.parent / "frontend"
if frontend_path.exists():
    app.mount("/static", StaticFiles(directory=str(frontend_path)), name="static")


@app.on_event("startup")
async def startup_event():
    """
    Load model on application startup.
    This ensures the model is loaded only once.
    """
    print("\n" + "=" * 60)
    print("🚀 Starting Handwritten Digit Recognizer API")
    print("=" * 60)
    
    model_path = Path(__file__).parent.parent / "model" / "model.h5"
    manager = ModelManager()
    
    if manager.load_model(str(model_path)):
        print("✅ API ready for predictions!")
    else:
        print("⚠️  Warning: Model could not be loaded. Predictions will fail.")
        print(f"   Expected model path: {model_path}")
    
    print("=" * 60 + "\n")


@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on application shutdown."""
    print("\n🛑 Shutting down API\n")


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": "Handwritten Digit Recognizer API",
        "version": "1.0.0",
        "endpoints": {
            "predict": "/predict/",
            "health": "/health/"
        }
    }


@app.get("/health/")
async def health_check():
    """
    Health check endpoint.
    Returns status and model availability.
    """
    manager = ModelManager()
    return {
        "status": "healthy",
        "model_loaded": manager.is_loaded()
    }


@app.post("/predict/")
async def predict(file: UploadFile = File(...)):
    """
    Predict digit from uploaded image.
    
    Args:
        file: Image file (PNG, JPG, etc.)
        
    Returns:
        JSON with predicted digit, confidence, and probabilities
        
    Raises:
        HTTPException: If image is invalid or prediction fails
    """
    try:
        # Validate file type
        if file.filename is None or not validate_image_file(file.filename):
            raise HTTPException(
                status_code=400,
                detail="Invalid file type. Allowed: PNG, JPG, JPEG, GIF, BMP"
            )
        
        # Check model is loaded
        manager = ModelManager()
        if not manager.is_loaded():
            raise HTTPException(
                status_code=503,
                detail="Model not loaded. Service unavailable."
            )
        
        # Read file content
        content = await file.read()
        
        if not content:
            raise HTTPException(
                status_code=400,
                detail="Empty file uploaded"
            )
        
        # Perform prediction
        result = predict_digit(content)
        
        return JSONResponse(
            status_code=200,
            content={
                "success": True,
                "predicted_digit": result['digit'],
                "confidence": round(result['confidence'], 4),
                "probabilities": {
                    digit: round(prob, 4)
                    for digit, prob in result['probabilities'].items()
                }
            }
        )
    
    except HTTPException as e:
        raise e
    
    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid image: {str(e)}"
        )
    
    except Exception as e:
        print(f"❌ Prediction error: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail="Internal server error during prediction"
        )


@app.get("/static/")
async def serve_frontend():
    """Serve frontend files."""
    try:
        frontend_path = Path(__file__).parent.parent / "frontend" / "index.html"
        if frontend_path.exists():
            with open(frontend_path, 'r') as f:
                return f.read()
        raise HTTPException(status_code=404, detail="Frontend not found")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# Error handlers
@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    """Custom HTTP exception handler."""
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "success": False,
            "error": exc.detail
        }
    )


@app.exception_handler(Exception)
async def general_exception_handler(request, exc):
    """Handle unexpected errors."""
    print(f"❌ Unexpected error: {str(exc)}")
    return JSONResponse(
        status_code=500,
        content={
            "success": False,
            "error": "Internal server error"
        }
    )


if __name__ == "__main__":
    import uvicorn
    
    print("\n" + "=" * 60)
    print("🎯 Handwritten Digit Recognizer API")
    print("=" * 60)
    print("\n📁 Project Structure:")
    print("   - Model: ../model/model.h5")
    print("   - Frontend: ../frontend/")
    print("\n🌐 API will be available at: http://localhost:8000")
    print("📊 API docs at: http://localhost:8000/docs")
    print("\n" + "=" * 60 + "\n")
    
    # Run the server
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
