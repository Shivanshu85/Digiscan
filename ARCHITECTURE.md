# Architecture Guide - Handwritten Digit Recognizer

## System Architecture Overview

```
┌─────────────────────────────────────────────────────────────┐
│                    USER BROWSER                              │
│  ┌──────────────────────────────────────────────────────┐   │
│  │  Frontend (HTML/CSS/JS)                              │   │
│  │  ┌─────────────┐  ┌──────────────┐                  │   │
│  │  │  Draw Tab   │  │  Upload Tab  │                  │   │
│  │  │  - Canvas   │  │  - File      │                  │   │
│  │  │  - Drawing  │  │  - Preview   │                  │   │
│  │  └─────────────┘  └──────────────┘                  │   │
│  │         │                │                           │   │
│  │         └────────┬───────┘                           │   │
│  │                  ▼                                    │   │
│  │         Prediction Request                           │   │
│  └──────────────────────────────────────────────────────┘   │
│         │                 │                                  │
│         │ HTTP POST       │ Multipart Form-Data             │
│         │ /predict/       │ (Image Blob)                    │
│         ▼                 ▼                                  │
└─────────────────────────────────────────────────────────────┘
                    │
                    │ CORS-enabled API Call
                    │
┌─────────────────────────────────────────────────────────────┐
│                   FASTAPI BACKEND                            │
│  ┌──────────────────────────────────────────────────────┐   │
│  │  Request Handler (/predict/)                         │   │
│  │  - Validate file type                               │   │
│  │  - Check file size                                  │   │
│  │  - Handle errors gracefully                         │   │
│  └──────────────────────────────────────────────────────┘   │
│                    │                                         │
│                    ▼                                         │
│  ┌──────────────────────────────────────────────────────┐   │
│  │  Image Preprocessing (utils.py)                      │   │
│  │  1. Convert to grayscale                            │   │
│  │  2. Resize to 28×28                                 │   │
│  │  3. Normalize [0,1]                                 │   │
│  │  4. Add batch & channel dims                        │   │
│  └──────────────────────────────────────────────────────┘   │
│                    │                                         │
│                    ▼                                         │
│  ┌──────────────────────────────────────────────────────┐   │
│  │  Model Inference (ModelManager)                      │   │
│  │  - Load model once at startup                       │   │
│  │  - Run prediction                                   │   │
│  │  - Extract results                                  │   │
│  └──────────────────────────────────────────────────────┘   │
│                    │                                         │
│                    ▼                                         │
│  ┌──────────────────────────────────────────────────────┐   │
│  │  Response Formatting                                 │   │
│  │  {                                                   │   │
│  │    "predicted_digit": 5,                            │   │
│  │    "confidence": 0.9958,                            │   │
│  │    "probabilities": {...}                           │   │
│  │  }                                                   │   │
│  └──────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
                    │
                    │ JSON Response
                    │
┌─────────────────────────────────────────────────────────────┐
│                  FRONTEND (Display)                          │
│  ┌──────────────────────────────────────────────────────┐   │
│  │  Results Display                                     │   │
│  │  - Predicted digit (large)                          │   │
│  │  - Confidence score                                 │   │
│  │  - Probability distribution                         │   │
│  └──────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
```

## Component Details

### 1. Frontend Layer (`frontend/`)

**Files:**
- `index.html` - Page structure & UI components
- `style.css` - Responsive styling
- `script.js` - Client-side logic

**Responsibilities:**
- Render drawing canvas for user input
- Handle file upload with drag-and-drop
- Make HTTP requests to backend
- Display prediction results
- Show probability distribution

**Key Features:**
- Tab system for Draw/Upload modes
- Real-time canvas drawing with smooth lines
- Image preview before upload
- Responsive mobile design
- Error handling and loading states

### 2. Backend API Layer (`backend/`)

**Files:**
- `main.py` - FastAPI application & endpoints
- `utils.py` - Model management & inference logic

**Structure:**

```python
# Endpoints
GET    /                # API info
GET    /health/        # Health check
POST   /predict/       # Main prediction endpoint
GET    /static/        # Serve frontend

# Key Components
ModelManager           # Singleton pattern for model loading
preprocess_image_bytes # Image preprocessing pipeline
predict_digit          # Inference wrapper
validate_image_file    # File validation
```

**Lifecycle:**
1. Server starts → `startup_event()` → Load model once
2. User sends image → POST `/predict/`
3. Validate image & load file
4. Preprocess image (grayscale, resize, normalize)
5. Run inference
6. Format & return results
7. Server shutdown → `shutdown_event()` → Cleanup

### 3. Model Layer (`model/`)

**Files:**
- `train.py` - Training script
- `preprocess.py` - Preprocessing utilities
- `model.h5` - Trained model file (generated)

**Model Architecture:**

```
Layer                  Output         Parameters
────────────────────────────────────────────
Input                  (28, 28, 1)    0
Conv2D (32)            (26, 26, 32)   320
MaxPool2D              (13, 13, 32)   0
Conv2D (64)            (11, 11, 64)   18,496
MaxPool2D              (5, 5, 64)     0
Conv2D (64)            (3, 3, 64)     36,928
Flatten                576            0
Dense (128)            128            73,856
Dropout (0.5)          128            0
Dense (10)             10             1,290
────────────────────────────────────────────
Total Parameters: 131,234 (Trainable: 131,234)
```

## Data Flow

### Image Upload Flow

```
User selects image
    │
    ▼
File validation (type, size)
    │
    ▼
Image preview in browser
    │
    ▼
User clicks "Predict"
    │
    ▼
FormData with image blob
    │
    ▼
POST /predict/
    ├─ File received
    ├─ Validate type
    ├─ Read bytes
    │
    ▼ preprocess_image_bytes()
    ├─ Open image as PIL Image
    ├─ Convert to grayscale
    ├─ Resize to 28×28
    ├─ Normalize [0, 1]
    ├─ Add dimensions
    │
    ▼ model.predict()
    ├─ Forward pass through CNN
    ├─ Output: logits [0-9]
    ├─ Softmax applied
    ├─ Get probabilities
    │
    ▼ Format response
    ├─ Extract prediction
    ├─ Extract confidence
    ├─ Build probability dict
    │
    ▼
JSON response
    │
    ▼
Display in frontend
    ├─ Show digit
    ├─ Show confidence
    ├─ Show distribution
```

### Canvas Drawing Flow

```
User moves mouse on canvas
    │
    ▼
Draw line (in real-time)
    │
    ▼
User clicks "Predict"
    │
    ▼
Convert canvas to blob
    │
    ▼
POST /predict/ (same as above)
```

## Key Design Decisions

### 1. Model Loading Strategy
- **Singleton Pattern**: Model loaded once at startup
- **Pros**: Fast inference, low memory
- **Cons**: Can't hot-reload model changes
- **Rationale**: Production use case requires consistency

### 2. Preprocessing Location
- **Client-side**: Canvas drawing
- **Server-side**: File upload
- **Rationale**: Canvas is browser-only, files need robust validation

### 3. Error Handling
- **Validation Layer**: Check file type, size before processing
- **Try-Catch**: Graceful error handling with informative messages
- **HTTP Status Codes**: Standard RESTful response codes

### 4. Frontend State Management
- **Vanilla JavaScript**: No frameworks for simplicity
- **DOM-based**: Direct element manipulation
- **Rationale**: Educational project, minimal dependencies

## Performance Characteristics

### Latency
```
Image Upload:         10-50 ms
Preprocessing:        5-20 ms
Model Inference:      50-100 ms
Response Formatting:  1-2 ms
────────────────────────────
Total Latency:        ~100-150 ms
```

### Throughput
- Sequential: ~6-10 requests/second (CPU)
- With async: Can handle concurrent requests
- Bottleneck: Model inference (GPU recommended for scaling)

### Resource Usage
```
Model Size:           ~5.2 MB (h5 format)
Memory per request:   ~10 MB (peak)
Startup time:         ~5-10 seconds (model loading)
```

## Validation & Error Handling

### File Validation
```
File Upload → Type Check → Size Check → Parse → Process
```

**Validation Steps:**
1. File extension check (png, jpg, gif, bmp)
2. File size check (max 5MB)
3. MIME type verification (optional)
4. Image format validation

**Error Responses:**
```json
{
  "success": false,
  "error": "Invalid file type. Allowed: PNG, JPG, JPEG, GIF, BMP"
}
```

### Image Preprocessing Validation
```
Bytes → PIL Image → Check dimensions → Resize → Normalize
```

**Validation Checks:**
1. Format can be opened as image
2. Has dimensions (not corrupted)
3. Successfully converts to grayscale
4. Resizes without losing data

## Deployment Considerations

### Docker
```dockerfile
# Single container runs everything:
# - Model serving
# - API endpoints
# - Frontend static files
```

### Scalability
- **Single instance**: Suitable for personal/development use
- **Multiple instances**: Use load balancer (Nginx)
- **GPU acceleration**: NVIDIA CUDA for faster inference
- **Model quantization**: Reduce size for edge deployment

### Security
- CORS configured (allow all origins in dev)
- File extension validation
- File size limits
- Input sanitization

## Future Enhancements

### Model Improvements
- [ ] Data augmentation (rotation, scaling)
- [ ] Ensemble models
- [ ] Transfer learning
- [ ] Multi-digit recognition

### API Enhancements
- [ ] Batch prediction endpoint
- [ ] Model performance metrics
- [ ] Request logging/monitoring
- [ ] Authentication/API keys

### Frontend Enhancements
- [ ] Digit confidence threshold adjustment
- [ ] Real-time predictions
- [ ] Prediction history
- [ ] Mobile app (React Native)

### Deployment
- [ ] Cloud deployment (AWS, GCP, Azure)
- [ ] Model versioning
- [ ] A/B testing
- [ ] Performance monitoring

---

## Testing Strategy

### Unit Tests
- Image preprocessing (correctness of transformation)
- Model inference (expected output shape)
- API endpoints (response format)

### Integration Tests
- End-to-end flow (upload → predict → response)
- Error scenarios (invalid files, corrupted data)
- Concurrent requests

### Performance Tests
- Benchmark inference speed
- Memory profiling
- Load testing (concurrent users)

---

**Last Updated:** 2024
**Maintainer:** ML Engineering Team
