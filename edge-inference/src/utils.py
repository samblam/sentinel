"""Utility functions for edge inference."""
import random
from typing import Dict, Tuple
from datetime import datetime, timezone

def generate_mock_gps(base_lat: float = 70.0, base_lon: float = -100.0) -> Dict[str, float]:
    """
    Generate mock GPS coordinates for Arctic deployment simulation.
    
    Args:
        base_lat: Base latitude (default: Arctic)
        base_lon: Base longitude (default: Arctic)
        
    Returns:
        Dictionary with lat/lon coordinates
    """
    # Add small random offset to simulate multiple sensors
    lat_offset = random.uniform(-0.01, 0.01)  # ~1km variation
    lon_offset = random.uniform(-0.01, 0.01)
    
    return {
        "latitude": round(base_lat + lat_offset, 6),
        "longitude": round(base_lon + lon_offset, 6),
        "altitude_m": round(random.uniform(0, 100), 2),  # Mock altitude
        "accuracy_m": round(random.uniform(5, 20), 2)     # Mock GPS accuracy
    }

def generate_node_id() -> str:
    """Generate mock edge node identifier."""
    node_types = ["sentry", "aerostat", "mobile", "fixed"]
    node_type = random.choice(node_types)
    node_num = random.randint(1, 99)
    return f"{node_type}-{node_num:02d}"

def get_timestamp() -> str:
    """Get ISO 8601 timestamp in UTC."""
    return datetime.now(timezone.utc).isoformat()

def format_detection_message(
    detections: Dict,
    node_id: str = None,
    gps: Dict = None
) -> Dict:
    """
    Format detection output with operational metadata.
    
    Args:
        detections: Raw detection results
        node_id: Edge node identifier
        gps: GPS coordinates
        
    Returns:
        Formatted detection message
    """
    if node_id is None:
        node_id = generate_node_id()
    
    if gps is None:
        gps = generate_mock_gps()
    
    return {
        "timestamp": get_timestamp(),
        "node_id": node_id,
        "location": gps,
        "detections": detections["detections"],
        "detection_count": detections["count"],
        "inference_time_ms": detections["inference_time_ms"],
        "model": detections["model"]
    }