"""Core inference logic for object detection."""
import torch
import time
from typing import Dict, List, Any
from pathlib import Path
import numpy as np
from PIL import Image

from .config import settings

class EdgeInferenceEngine:
    """Lightweight inference engine optimized for edge deployment."""
    
    def __init__(self):
        """Initialize model and configuration."""
        self.model = None
        self.device = torch.device(settings.DEVICE)
        self.load_model()
    
    def load_model(self):
        """Load YOLOv5 model from torch hub."""
        print(f"Loading {settings.MODEL_NAME} model...")
        start = time.time()
        
        # Load pre-trained model
        self.model = torch.hub.load(
            'ultralytics/yolov5', 
            settings.MODEL_NAME,
            pretrained=True
        )
        
        # Configure model
        self.model.conf = settings.CONFIDENCE_THRESHOLD
        self.model.iou = settings.IOU_THRESHOLD
        self.model.max_det = settings.MAX_DETECTIONS
        self.model.to(self.device)
        
        load_time = time.time() - start
        print(f"Model loaded in {load_time:.2f}s")
        
        # Get model size
        model_size = sum(p.numel() for p in self.model.parameters()) / 1e6
        print(f"Model parameters: {model_size:.2f}M")
    
    def detect(self, image_path: str) -> Dict[str, Any]:
        """
        Run inference on a single image.
        
        Args:
            image_path: Path to image file
            
        Returns:
            Dictionary containing detections and metadata
        """
        start_time = time.time()
        
        # Run inference
        results = self.model(image_path)
        
        # Extract detections
        detections = results.pandas().xyxy[0].to_dict('records')
        
        inference_time = (time.time() - start_time) * 1000  # Convert to ms
        
        # Format output
        formatted_detections = [
            {
                "bbox": {
                    "xmin": det["xmin"],
                    "ymin": det["ymin"],
                    "xmax": det["xmax"],
                    "ymax": det["ymax"]
                },
                "class": det["name"],
                "confidence": float(det["confidence"]),
                "class_id": int(det["class"])
            }
            for det in detections
        ]
        
        return {
            "detections": formatted_detections,
            "count": len(formatted_detections),
            "inference_time_ms": round(inference_time, 2),
            "model": settings.MODEL_NAME,
            "image_shape": results.imgs[0].shape
        }
    
    def detect_batch(self, image_paths: List[str]) -> List[Dict[str, Any]]:
        """
        Run inference on multiple images.
        
        Args:
            image_paths: List of image file paths
            
        Returns:
            List of detection results
        """
        results = []
        for path in image_paths:
            results.append(self.detect(path))
        return results
    
    def get_model_info(self) -> Dict[str, Any]:
        """Get model metadata and performance characteristics."""
        param_count = sum(p.numel() for p in self.model.parameters())
        param_size_mb = param_count * 4 / (1024 ** 2)  # Assuming float32
        
        return {
            "model_name": settings.MODEL_NAME,
            "parameters": param_count,
            "size_mb": round(param_size_mb, 2),
            "device": str(self.device),
            "confidence_threshold": settings.CONFIDENCE_THRESHOLD,
            "iou_threshold": settings.IOU_THRESHOLD
        }

# Singleton instance
_engine = None

def get_engine() -> EdgeInferenceEngine:
    """Get or create inference engine singleton."""
    global _engine
    if _engine is None:
        _engine = EdgeInferenceEngine()
    return _engine