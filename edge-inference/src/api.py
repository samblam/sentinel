"""FastAPI application for edge inference."""
from fastapi import FastAPI, File, UploadFile, HTTPException, Query
from fastapi.responses import JSONResponse
import tempfile
import os
from typing import Optional

from .inference import get_engine
from .utils import format_detection_message, generate_mock_gps, generate_node_id
from .config import settings

# Initialize FastAPI app
app = FastAPI(
    title="Sentinel Edge Inference API",
    description="Lightweight object detection optimized for Arctic/remote edge deployment",
    version="1.0.0"
)

# Initialize inference engine (loads model on startup)
engine = get_engine()

@app.get("/")
async def root():
    """Health check endpoint."""
    return {
        "status": "operational",
        "service": "Sentinel Edge Inference",
        "model": settings.MODEL_NAME
    }

@app.get("/health")
async def health():
    """Detailed health check with model info."""
    model_info = engine.get_model_info()
    return {
        "status": "healthy",
        "model": model_info,
        "settings": {
            "confidence_threshold": settings.CONFIDENCE_THRESHOLD,
            "device": settings.DEVICE
        }
    }

@app.post("/detect")
async def detect_objects(
    file: UploadFile = File(...),
    node_id: Optional[str] = Query(None, description="Edge node identifier"),
    latitude: Optional[float] = Query(None, description="GPS latitude"),
    longitude: Optional[float] = Query(None, description="GPS longitude")
):
    """
    Detect objects in uploaded image.
    
    Args:
        file: Image file (JPEG, PNG)
        node_id: Optional edge node ID
        latitude: Optional GPS latitude
        longitude: Optional GPS longitude
        
    Returns:
        Detection results with metadata
    """
    # Validate file size
    contents = await file.read()
    if len(contents) > settings.MAX_IMAGE_SIZE:
        raise HTTPException(
            status_code=413,
            detail=f"Image too large. Max size: {settings.MAX_IMAGE_SIZE / (1024*1024)}MB"
        )
    
    # Save to temporary file
    with tempfile.NamedTemporaryFile(delete=False, suffix=".jpg") as tmp:
        tmp.write(contents)
        tmp_path = tmp.name
    
    try:
        # Run inference
        detections = engine.detect(tmp_path)
        
        # Generate or use provided metadata
        if node_id is None:
            node_id = generate_node_id()
        
        if latitude is None or longitude is None:
            gps = generate_mock_gps()
        else:
            gps = {
                "latitude": latitude,
                "longitude": longitude,
                "altitude_m": 0,
                "accuracy_m": 10
            }
        
        # Format response
        response = format_detection_message(detections, node_id, gps)
        
        return JSONResponse(content=response)
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Inference error: {str(e)}")
    
    finally:
        # Clean up temporary file
        if os.path.exists(tmp_path):
            os.unlink(tmp_path)

@app.get("/model/info")
async def model_info():
    """Get model metadata and capabilities."""
    return engine.get_model_info()

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "src.api:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=True
    )