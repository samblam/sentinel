"""Tests for inference engine."""
import pytest
from pathlib import Path
import requests
from PIL import Image
import numpy as np

# Create a test image
def create_test_image(path: str, size=(640, 480)):
    """Create a simple test image."""
    img = Image.new('RGB', size, color='white')
    img.save(path)
    return path

@pytest.fixture
def test_image(tmp_path):
    """Fixture providing a test image."""
    img_path = tmp_path / "test.jpg"
    return create_test_image(str(img_path))

def test_inference_engine_loads():
    """Test that inference engine initializes."""
    from src.inference import get_engine
    engine = get_engine()
    assert engine.model is not None

def test_detection_format(test_image):
    """Test detection output format."""
    from src.inference import get_engine
    engine = get_engine()
    
    result = engine.detect(test_image)
    
    assert "detections" in result
    assert "count" in result
    assert "inference_time_ms" in result
    assert "model" in result
    assert isinstance(result["detections"], list)
    assert isinstance(result["inference_time_ms"], float)

def test_mock_gps():
    """Test GPS coordinate generation."""
    from src.utils import generate_mock_gps
    
    gps = generate_mock_gps()
    
    assert "latitude" in gps
    assert "longitude" in gps
    assert 69 < gps["latitude"] < 71  # Near Arctic base
    assert -101 < gps["longitude"] < -99

# Integration test (run when API is running)
def test_api_endpoint():
    """Test API endpoint (requires running server)."""
    # This would be run separately with server running
    pass