"""
FastAPI REST API for DCGAN image generation.
Provides endpoints for generating synthetic crop leaf disease images.
"""

from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.responses import FileResponse, StreamingResponse
from pydantic import BaseModel
from typing import Optional, List
import numpy as np
import tensorflow as tf
import os
import io
import json
from datetime import datetime
import uuid
import zipfile

# Initialize FastAPI app
app = FastAPI(
    title="Crop Leaf DCGAN API",
    description="API for generating synthetic crop leaf disease images",
    version="1.0.0"
)

# Pydantic models for request/response
class GenerationRequest(BaseModel):
    """Request model for image generation."""
    crop_type: str = "tomato"
    disease_type: str = "early_blight"
    num_images: int = 16
    random_seed: Optional[int] = None
    temperature: float = 1.0


class GenerationResponse(BaseModel):
    """Response model for generation."""
    request_id: str
    crop_type: str
    disease_type: str
    num_images: int
    status: str
    message: str


class HealthResponse(BaseModel):
    """Health check response."""
    status: str
    version: str
    timestamp: str


class ModelInfoResponse(BaseModel):
    """Model information response."""
    latent_dim: int
    output_size: int
    supported_crops: List[str]
    supported_diseases: List[str]
    version: str


# Global variables for models
generators = {}
supported_crops = ["tomato", "potato", "grape"]
supported_diseases = ["healthy", "early_blight", "late_blight", "bacterial_spot"]


# Utility functions
@app.on_event("startup")
async def startup_event():
    """Load models on startup."""
    print("Loading DCGAN models...")
    # Models would be loaded here
    # For demo, we'll create a simple generator
    pass


def load_generator(crop_type: str, disease_type: str) -> tf.keras.Model:
    """Load generator for specific crop and disease."""
    model_key = f"{crop_type}_{disease_type}"
    
    if model_key not in generators:
        # In production, load from checkpoints directory
        model_path = f"checkpoints/{crop_type}/G_model_{disease_type}.keras"
        
        if os.path.exists(model_path):
            generators[model_key] = tf.keras.models.load_model(model_path)
        else:
            raise FileNotFoundError(f"Model not found: {model_path}")
    
    return generators[model_key]


# API Endpoints
@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint."""
    return HealthResponse(
        status="healthy",
        version="1.0.0",
        timestamp=datetime.now().isoformat()
    )


@app.get("/info", response_model=ModelInfoResponse)
async def model_info():
    """Get model information."""
    return ModelInfoResponse(
        latent_dim=100,
        output_size=64,
        supported_crops=supported_crops,
        supported_diseases=supported_diseases,
        version="1.0.0"
    )


@app.post("/generate", response_model=GenerationResponse)
async def generate_images(request: GenerationRequest):
    """
    Generate synthetic crop leaf disease images.
    
    Args:
        request: GenerationRequest with parameters
    
    Returns:
        GenerationResponse with request details
    """
    # Validation
    if request.crop_type not in supported_crops:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported crop type: {request.crop_type}. Supported: {supported_crops}"
        )
    
    if request.disease_type not in supported_diseases:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported disease type: {request.disease_type}. Supported: {supported_diseases}"
        )
    
    if request.num_images < 1 or request.num_images > 1000:
        raise HTTPException(
            status_code=400,
            detail="num_images must be between 1 and 1000"
        )
    
    # Generate unique request ID
    request_id = str(uuid.uuid4())
    
    try:
        # Load generator
        generator = load_generator(request.crop_type, request.disease_type)
        
        # Set random seed if provided
        if request.random_seed is not None:
            np.random.seed(request.random_seed)
            tf.random.set_seed(request.random_seed)
        
        # Generate latent vectors
        latent_vectors = np.random.normal(
            0,
            request.temperature,
            (request.num_images, 100)
        )
        latent_vectors = tf.constant(latent_vectors, dtype=tf.float32)
        
        # Generate images
        generated_images = generator(latent_vectors, training=False).numpy()
        
        # Store in session (in production, save to disk or database)
        # For now, we'll return success
        
        return GenerationResponse(
            request_id=request_id,
            crop_type=request.crop_type,
            disease_type=request.disease_type,
            num_images=request.num_images,
            status="success",
            message=f"Successfully generated {request.num_images} images"
        )
    
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error generating images: {str(e)}"
        )


@app.post("/generate-and-download")
async def generate_and_download(request: GenerationRequest):
    """
    Generate images and return as ZIP file.
    
    Args:
        request: GenerationRequest with parameters
    
    Returns:
        ZIP file with generated images
    """
    try:
        # Load generator
        generator = load_generator(request.crop_type, request.disease_type)
        
        # Set random seed if provided
        if request.random_seed is not None:
            np.random.seed(request.random_seed)
            tf.random.set_seed(request.random_seed)
        
        # Generate latent vectors
        latent_vectors = np.random.normal(
            0,
            request.temperature,
            (request.num_images, 100)
        )
        latent_vectors = tf.constant(latent_vectors, dtype=tf.float32)
        
        # Generate images
        generated_images = generator(latent_vectors, training=False).numpy()
        
        # Denormalize
        generated_images = ((generated_images + 1) / 2 * 255).astype(np.uint8)
        
        # Create ZIP file in memory
        zip_buffer = io.BytesIO()
        
        with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zip_file:
            for idx, img_array in enumerate(generated_images):
                # Convert to PNG bytes
                from PIL import Image
                img_pil = Image.fromarray(img_array)
                
                img_bytes = io.BytesIO()
                img_pil.save(img_bytes, format='PNG')
                img_bytes.seek(0)
                
                # Add to ZIP
                filename = f"{request.disease_type}_{idx:05d}.png"
                zip_file.writestr(filename, img_bytes.getvalue())
        
        zip_buffer.seek(0)
        
        return StreamingResponse(
            iter([zip_buffer.getvalue()]),
            media_type="application/zip",
            headers={"Content-Disposition": "attachment; filename=synthetic_images.zip"}
        )
    
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error: {str(e)}"
        )


@app.get("/supported-crops")
async def get_supported_crops():
    """Get list of supported crops."""
    return {"crops": supported_crops}


@app.get("/supported-diseases")
async def get_supported_diseases():
    """Get list of supported diseases."""
    return {"diseases": supported_diseases}


# Error handlers
@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    """Custom HTTP exception handler."""
    return {
        "error": exc.detail,
        "status_code": exc.status_code
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
