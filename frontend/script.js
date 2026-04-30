/**
 * Frontend JavaScript for Handwritten Digit Recognizer
 * Handles canvas drawing, image upload, and API communication
 */

// ============================================================================
// CONSTANTS & CONFIGURATION
// ============================================================================

const API_ENDPOINT = 'http://localhost:8000/predict/';
const CANVAS_SIZE = 280;
const LINE_WIDTH = 4;
const LINE_COLOR = '#000000';

// ============================================================================
// DOM ELEMENTS
// ============================================================================

// Canvas & Draw Tab
const drawingCanvas = document.getElementById('drawingCanvas');
const canvasCtx = drawingCanvas.getContext('2d');
const clearBtn = document.getElementById('clearBtn');
const predictDrawBtn = document.getElementById('predictDrawBtn');

// Upload Tab
const imageInput = document.getElementById('imageInput');
const previewContainer = document.getElementById('previewContainer');
const previewImage = document.getElementById('previewImage');
const predictUploadBtn = document.getElementById('predictUploadBtn');

// Results
const resultsSection = document.getElementById('resultsSection');
const predictedDigitDisplay = document.getElementById('predictedDigit');
const confidenceValue = document.getElementById('confidenceValue');
const confidenceBar = document.getElementById('confidenceBar');
const probabilitiesList = document.getElementById('probabilitiesList');

// Loading & Error
const loadingSpinner = document.getElementById('loadingSpinner');
const errorMessage = document.getElementById('errorMessage');

// Tabs
const tabButtons = document.querySelectorAll('.tab-button');
const tabContents = document.querySelectorAll('.tab-content');

// ============================================================================
// INITIALIZATION
// ============================================================================

document.addEventListener('DOMContentLoaded', () => {
    initializeCanvas();
    attachEventListeners();
    setCanvasBackground();
    console.log('✅ Application initialized');
});

function initializeCanvas() {
    /**
     * Initialize drawing canvas properties
     */
    drawingCanvas.width = CANVAS_SIZE;
    drawingCanvas.height = CANVAS_SIZE;
    
    // Set canvas context properties
    canvasCtx.lineCap = 'round';
    canvasCtx.lineJoin = 'round';
    canvasCtx.lineWidth = LINE_WIDTH;
    canvasCtx.strokeStyle = LINE_COLOR;
}

function setCanvasBackground() {
    /**
     * Set canvas background to white
     */
    canvasCtx.fillStyle = '#FFFFFF';
    canvasCtx.fillRect(0, 0, CANVAS_SIZE, CANVAS_SIZE);
}

function attachEventListeners() {
    /**
     * Attach all event listeners to DOM elements
     */
    
    // Tab switching
    tabButtons.forEach(button => {
        button.addEventListener('click', handleTabSwitch);
    });
    
    // Canvas drawing
    drawingCanvas.addEventListener('mousedown', startDrawing);
    drawingCanvas.addEventListener('mousemove', draw);
    drawingCanvas.addEventListener('mouseup', stopDrawing);
    drawingCanvas.addEventListener('mouseout', stopDrawing);
    
    // Touch support for mobile
    drawingCanvas.addEventListener('touchstart', handleTouchStart);
    drawingCanvas.addEventListener('touchmove', handleTouchMove);
    drawingCanvas.addEventListener('touchend', stopDrawing);
    
    // Canvas buttons
    clearBtn.addEventListener('click', clearCanvas);
    predictDrawBtn.addEventListener('click', predictFromCanvas);
    
    // File upload
    imageInput.addEventListener('change', handleFileSelect);
    
    // Drag and drop for file upload
    const uploadBox = document.querySelector('.upload-box');
    uploadBox.addEventListener('dragover', handleDragOver);
    uploadBox.addEventListener('dragleave', handleDragLeave);
    uploadBox.addEventListener('drop', handleDrop);
    
    // Predict button
    predictUploadBtn.addEventListener('click', predictFromUpload);
}

// ============================================================================
// TAB MANAGEMENT
// ============================================================================

function handleTabSwitch(event) {
    /**
     * Handle tab switching
     */
    const tabName = event.target.dataset.tab;
    
    // Hide all tabs
    tabContents.forEach(tab => tab.classList.remove('active'));
    
    // Remove active from all buttons
    tabButtons.forEach(btn => btn.classList.remove('active'));
    
    // Show selected tab
    document.getElementById(tabName).classList.add('active');
    event.target.classList.add('active');
    
    clearErrors();
}

// ============================================================================
// CANVAS DRAWING
// ============================================================================

let isDrawing = false;
let lastX = 0;
let lastY = 0;

function startDrawing(event) {
    /**
     * Start drawing on canvas
     */
    isDrawing = true;
    const rect = drawingCanvas.getBoundingClientRect();
    lastX = event.clientX - rect.left;
    lastY = event.clientY - rect.top;
}

function draw(event) {
    /**
     * Draw on canvas while mouse is moving
     */
    if (!isDrawing) return;
    
    const rect = drawingCanvas.getBoundingClientRect();
    const currentX = event.clientX - rect.left;
    const currentY = event.clientY - rect.top;
    
    // Draw line
    canvasCtx.beginPath();
    canvasCtx.moveTo(lastX, lastY);
    canvasCtx.lineTo(currentX, currentY);
    canvasCtx.stroke();
    
    lastX = currentX;
    lastY = currentY;
}

function stopDrawing() {
    /**
     * Stop drawing on canvas
     */
    isDrawing = false;
}

function handleTouchStart(event) {
    /**
     * Handle touch start on canvas
     */
    event.preventDefault();
    const touch = event.touches[0];
    const mouseEvent = new MouseEvent('mousedown', {
        clientX: touch.clientX,
        clientY: touch.clientY
    });
    drawingCanvas.dispatchEvent(mouseEvent);
}

function handleTouchMove(event) {
    /**
     * Handle touch move on canvas
     */
    event.preventDefault();
    const touch = event.touches[0];
    const mouseEvent = new MouseEvent('mousemove', {
        clientX: touch.clientX,
        clientY: touch.clientY
    });
    drawingCanvas.dispatchEvent(mouseEvent);
}

function clearCanvas() {
    /**
     * Clear the drawing canvas
     */
    setCanvasBackground();
    clearErrors();
    console.log('🗑️  Canvas cleared');
}

// ============================================================================
// FILE UPLOAD
// ============================================================================

function handleFileSelect(event) {
    /**
     * Handle file selection from input
     */
    const file = event.target.files[0];
    if (!file) return;
    
    handleFileUpload(file);
}

function handleDragOver(event) {
    /**
     * Handle drag over upload area
     */
    event.preventDefault();
    event.stopPropagation();
    document.querySelector('.upload-label').style.backgroundColor = 'rgba(99, 102, 241, 0.15)';
}

function handleDragLeave(event) {
    /**
     * Handle drag leave upload area
     */
    event.preventDefault();
    event.stopPropagation();
    document.querySelector('.upload-label').style.backgroundColor = '';
}

function handleDrop(event) {
    /**
     * Handle file drop on upload area
     */
    event.preventDefault();
    event.stopPropagation();
    
    document.querySelector('.upload-label').style.backgroundColor = '';
    
    const files = event.dataTransfer.files;
    if (files.length > 0) {
        handleFileUpload(files[0]);
    }
}

function handleFileUpload(file) {
    /**
     * Process uploaded file and show preview
     */
    
    // Validate file type
    const validTypes = ['image/png', 'image/jpeg', 'image/gif', 'image/bmp'];
    if (!validTypes.includes(file.type)) {
        showError('Invalid file type. Please upload PNG, JPG, GIF, or BMP');
        return;
    }
    
    // Validate file size (5MB max)
    const maxSize = 5 * 1024 * 1024;
    if (file.size > maxSize) {
        showError('File too large. Maximum size is 5MB');
        return;
    }
    
    // Read and display preview
    const reader = new FileReader();
    reader.onload = (event) => {
        previewImage.src = event.target.result;
        previewContainer.style.display = 'flex';
        clearErrors();
        console.log('📤 File uploaded:', file.name);
    };
    reader.readAsDataURL(file);
}

// ============================================================================
// PREDICTION
// ============================================================================

async function predictFromCanvas() {
    /**
     * Make prediction from canvas drawing
     */
    // Convert canvas to blob
    drawingCanvas.toBlob(async (blob) => {
        if (!blob) {
            showError('Canvas is empty. Please draw a digit first.');
            return;
        }
        
        // Convert blob to File with proper filename
        const file = new File([blob], 'canvas_drawing.png', { type: 'image/png' });
        await makePrediction(file);
    });
}

async function predictFromUpload() {
    /**
     * Make prediction from uploaded image
     */
    if (!imageInput.files || imageInput.files.length === 0) {
        showError('No file selected. Please upload an image.');
        return;
    }
    
    const file = imageInput.files[0];
    await makePrediction(file);
}

async function makePrediction(imageData) {
    /**
     * Send image to API and handle response
     */
    
    try {
        clearErrors();
        showLoading(true);
        
        // Prepare form data
        const formData = new FormData();
        formData.append('file', imageData);
        
        console.log('🔄 Sending prediction request...');
        
        // Make API call
        const response = await fetch(API_ENDPOINT, {
            method: 'POST',
            body: formData
        });
        
        if (!response.ok) {
            const errorData = await response.json();
            throw new Error(errorData.detail || 'Prediction failed');
        }
        
        const result = await response.json();
        
        if (result.success) {
            displayResults(result);
            console.log('✅ Prediction successful:', result);
        } else {
            throw new Error(result.error || 'Unknown error occurred');
        }
        
    } catch (error) {
        console.error('❌ Prediction error:', error);
        showError(`Error: ${error.message}`);
    } finally {
        showLoading(false);
    }
}

function displayResults(result) {
    /**
     * Display prediction results
     */
    
    // Show results section
    resultsSection.style.display = 'block';
    
    // Predicted digit
    predictedDigitDisplay.textContent = result.predicted_digit;
    
    // Confidence
    const confidencePercent = Math.round(result.confidence * 100);
    confidenceValue.textContent = `${confidencePercent}%`;
    
    // Confidence bar animation
    setTimeout(() => {
        confidenceBar.style.width = `${confidencePercent}%`;
    }, 100);
    
    // Probability distribution
    displayProbabilities(result.probabilities);
    
    // Scroll to results
    setTimeout(() => {
        resultsSection.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
    }, 100);
}

function displayProbabilities(probabilities) {
    /**
     * Display probability distribution chart
     */
    
    probabilitiesList.innerHTML = '';
    
    // Sort probabilities by value (descending)
    const sorted = Object.entries(probabilities)
        .sort((a, b) => b[1] - a[1]);
    
    sorted.forEach(([digit, probability]) => {
        const percent = Math.round(probability * 100);
        
        const item = document.createElement('div');
        item.className = 'probability-item';
        item.innerHTML = `
            <div class="probability-digit">Digit: ${digit}</div>
            <div class="probability-bar-container">
                <div class="probability-bar">
                    <div class="probability-fill" style="width: 0%"></div>
                </div>
            </div>
            <div class="probability-percent">${percent}%</div>
        `;
        
        probabilitiesList.appendChild(item);
        
        // Animate bar
        setTimeout(() => {
            item.querySelector('.probability-fill').style.width = `${percent}%`;
        }, 50);
    });
}

// ============================================================================
// UI HELPERS
// ============================================================================

function showLoading(show) {
    /**
     * Show/hide loading spinner
     */
    loadingSpinner.style.display = show ? 'flex' : 'none';
}

function showError(message) {
    /**
     * Show error message
     */
    errorMessage.textContent = message;
    errorMessage.style.display = 'block';
    console.error('⚠️', message);
}

function clearErrors() {
    /**
     * Clear error messages
     */
    errorMessage.style.display = 'none';
    errorMessage.textContent = '';
}

// ============================================================================
// UTILITIES
// ============================================================================

// Log application start
console.log('%cHandwritten Digit Recognizer', 'font-size: 20px; font-weight: bold; color: #6366f1;');
console.log('%cMade with ❤️ using FastAPI + CNN', 'font-size: 12px; color: #64748b;');
