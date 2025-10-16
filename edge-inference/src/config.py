
"""Configuration for edge inference engine."""
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    # Model settings
    MODEL_NAME: str = "yolov5n"  # nano version for edge
    CONFIDENCE_THRESHOLD: float = 0.25
    IOU_THRESHOLD: float = 0.45
    MAX_DETECTIONS: int = 100
    
    # Performance settings
    DEVICE: str = "cpu"  # Use "cuda" if GPU available
    BATCH_SIZE: int = 1
    
    # API settings
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    MAX_IMAGE_SIZE: int = 10 * 1024 * 1024  # 10MB
    
    # Arctic/remote simulation settings
    MOCK_GPS: bool = True
    DEFAULT_LAT: float = 70.0  # Arctic latitude
    DEFAULT_LON: float = -100.0  # Arctic longitude
    
    class Config:
        env_file = ".env"

settings = Settings()