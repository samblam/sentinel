# Edge Inference Engine

Lightweight object detection optimized for bandwidth-constrained edge deployment.

## Overview

The Edge Inference Engine provides object detection using YOLOv5-nano, designed for:
- **Bandwidth optimization:** 500x reduction (1KB JSON vs 500KB image)
- **Edge deployment:** CPU-only operation, no GPU required
- **Low latency:** <100ms inference target
- **Operational metadata:** GPS coordinates, node IDs, timestamps
- **Standalone operation:** No cloud dependencies

## Development Status

**Current Phase:** Implementation complete, deployment testing in progress  
**Last Updated:** November 7, 2024  
**Next Milestone:** Production deployment and performance validation

## Features

- ✅ YOLOv5-nano object detection (80 COCO classes)
- ✅ RESTful API with async support
- ✅ Mock GPS coordinate generation for multi-sensor simulation
- ✅ Automatic node ID assignment
- ✅ Docker containerization
- 🚧 Production deployment (scheduled)
- 🚧 Performance benchmarking (scheduled)

## Quick Start

### Local Development

```bash
# Setup
cd edge-inference
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt

# Run API server
uvicorn src.api:app --reload --port 8000

# Open browser to see API docs
# http://localhost:8000/docs
```

### Test the API

```bash
# Health check
curl http://localhost:8000/health

# Detect objects in image
curl -X POST "http://localhost:8000/detect" \
  -F "file=@test_image.jpg" \
  -F "node_id=sentry-01"

# Get model info
curl http://localhost:8000/model/info
```

### Docker Deployment

```bash
# Build image
docker build -t sentinel-edge:v1 .

# Run container
docker run -p 8000:8000 sentinel-edge:v1

# Test
curl http://localhost:8000/health
```

## API Reference

### POST /detect

Detect objects in uploaded image.

**Request:**
```bash
curl -X POST "http://localhost:8000/detect" \
  -F "file=@image.jpg" \
  -F "node_id=sentry-01" \
  -F "latitude=70.5" \
  -F "longitude=-100.2"
```

**Response:**
```json
{
  "timestamp": "2024-11-07T15:30:45.123Z",
  "node_id": "sentry-01",
  "location": {
    "latitude": 70.5,
    "longitude": -100.2,
    "altitude_m": 45.2,
    "accuracy_m": 10.0
  },
  "detections": [
    {
      "bbox": {
        "xmin": 100,
        "ymin": 150,
        "xmax": 300,
        "ymax": 400
      },
      "class": "person",
      "confidence": 0.89,
      "class_id": 0
    }
  ],
  "detection_count": 1,
  "inference_time_ms": 87.3,
  "model": "yolov5n"
}
```

### GET /health

Health check with model information.

**Response:**
```json
{
  "status": "healthy",
  "model": {
    "model_name": "yolov5n",
    "parameters": 1867405,
    "size_mb": 7.15,
    "device": "cpu",
    "confidence_threshold": 0.25,
    "iou_threshold": 0.45
  }
}
```

### GET /model/info

Get detailed model metadata.

## Performance Characteristics

**Status:** Projected performance based on YOLOv5-nano specifications  
**Validation:** Scheduled for production deployment testing

### Model Specifications

| Characteristic | Value | Notes |
|----------------|-------|-------|
| Model Size | 7.5MB | YOLOv5-nano specification |
| Parameters | ~1.9M | Lightweight for edge deployment |
| Accuracy (mAP) | 76.3% | COCO dataset benchmark |
| Device | CPU | No GPU required |

### Expected Performance

| Metric | Target | Basis |
|--------|--------|-------|
| Inference Time | <100ms | YOLOv5n CPU benchmarks |
| Memory Usage | <300MB | Estimated runtime footprint |
| Bandwidth Reduction | 500x | 1KB JSON vs 500KB image |
| Startup Time | <5s | Model load time |

**Note:** Actual performance will be measured and documented after deployment testing.

### Bandwidth Optimization (Design)

| Stage | Size | Type |
|-------|------|------|
| Input Image | ~500KB | JPEG compressed |
| Detection Output | ~1KB | JSON |
| **Reduction** | **500x** | Bandwidth savings |

This bandwidth reduction is achieved through local inference - only detection metadata is transmitted, not raw imagery.

## Design Decisions

### Why YOLOv5-nano?

**Considered alternatives:**
- YOLOv5s (45MB, faster, 81% mAP) - Too large for edge
- MobileNet-SSD (20MB, 60ms, 68% mAP) - Lower accuracy
- YOLOv8n (6MB, 70ms, 78% mAP) - Viable alternative

**Decision:** YOLOv5-nano provides best size/speed/accuracy tradeoff for bandwidth-constrained deployment where:
- Model size matters (OTA updates over limited bandwidth)
- CPU-only operation is acceptable
- Moderate accuracy is sufficient (surveillance, not medical/critical)

### Why FastAPI?

- **Async support:** Ready for WebSocket integration (future modules)
- **Auto documentation:** Built-in Swagger UI at `/docs`
- **Performance:** Comparable to Go/Node.js for HTTP workloads
- **Python ecosystem:** Seamless ML model integration
- **Development speed:** Fast iteration, easy maintenance

### Architecture Choices

**Stateless Design:**
- Each request is independent (horizontal scaling ready)
- No session management (simpler deployment)
- Model loaded once at startup (fast inference)

**Operational Metadata:**
- GPS coordinates for geolocation
- Node IDs for multi-sensor identification
- Timestamps for event correlation
- Designed for distributed sensor networks

**Standalone Operation:**
- No external API calls during inference
- No cloud dependencies
- Continues operating during connectivity loss
- Results can be queued for later transmission (Module 2)

## Edge Deployment Considerations

### Bandwidth Constraints

**Challenge:** SATCOM links in remote areas often provide 1-5 Mbps shared bandwidth

**Approach:**
- Process data locally at the edge
- Transmit detection metadata only (~1KB)
- Avoid sending raw imagery (~500KB)
- **Result:** 500x bandwidth reduction enables multi-sensor deployment

### CPU-Only Architecture

**Characteristic:** No GPU required for inference

**Implications:**
- Deployable on COTS hardware (Raspberry Pi, Jetson, NUC)
- Lower power consumption vs GPU-based systems
- Suitable for battery/solar powered edge nodes
- Simpler hardware requirements and maintenance

**Note:** Actual power consumption testing planned for field deployment phase.

### Intermittent Connectivity

**Design Principle:** Edge-first architecture

**Characteristics:**
- Local inference continues during network outages
- No cloud dependency for core detection functionality
- Detections can be queued for later transmission
- Resilient queue system planned (Module 2)

## Bandwidth-Constrained Environments

This implementation is designed for environments where:
- Satellite communications provide limited bandwidth
- Multiple sensors share network capacity
- Connectivity is intermittent or unreliable
- Real-time decisions require local processing

**Key Insight:** By moving inference to the edge and transmitting only detection metadata, we enable real-time surveillance in bandwidth-constrained environments that would otherwise be impractical.

## Next Steps

### Immediate (This Week)
- [ ] Deploy to production environment
- [ ] Conduct performance benchmarking
- [ ] Measure actual inference times
- [ ] Validate bandwidth characteristics

### Integration (Module 2)
- [ ] Resilient queue system for intermittent connectivity
- [ ] Network failure handling and retry logic
- [ ] Detection result persistence
- [ ] Multi-node coordination

### Optimization (Future)
- [ ] ONNX conversion for potential 2x speed improvement
- [ ] Batch processing for multiple images
- [ ] Confidence thresholding by object class
- [ ] Detection result caching

### Deployment Enhancements (Future)
- [ ] Kubernetes deployment manifests
- [ ] ARM64 optimization for edge devices
- [ ] Multi-architecture Docker builds
- [ ] Field deployment testing in actual constrained environments

## Troubleshooting

### Model Download Issues
```bash
# Pre-download model manually
python -c "import torch; torch.hub.load('ultralytics/yolov5', 'yolov5n')"
```

### Memory Issues
```bash
# Reduce max detections
export MAX_DETECTIONS=50

# Check current memory usage
docker stats sentinel-edge
```

### Slow Inference
```bash
# Check which device is being used
curl http://localhost:8000/health | jq '.model.device'

# For optimization:
# - Consider ONNX conversion
# - Reduce input image size
# - Profile with torch.profiler
```

## File Structure

```
edge-inference/
├── src/
│   ├── __init__.py
│   ├── api.py              # FastAPI application
│   ├── inference.py        # Core inference logic
│   ├── utils.py            # Helper functions (GPS, formatting)
│   └── config.py           # Configuration management
├── tests/
│   └── test_inference.py   # Unit tests
├── Dockerfile              # Container definition
├── requirements.txt        # Python dependencies
└── README.md              # This file
```

## Dependencies

Core dependencies:
```txt
torch>=2.0.0               # ML framework
torchvision>=0.15.0        # Computer vision utilities
ultralytics>=8.0.0         # YOLOv5 implementation
fastapi>=0.104.0           # Web framework
uvicorn[standard]>=0.24.0  # ASGI server
python-multipart>=0.0.6    # File upload support
pillow>=10.0.0             # Image processing
opencv-python>=4.8.0       # Computer vision
pydantic-settings>=2.0.0   # Configuration management
```

See `requirements.txt` for complete dependency list.

## Contributing

This module is part of the Sentinel project - a distributed edge surveillance system designed for bandwidth-constrained, intermittently-connected environments.

For overall system architecture, see [../docs/architecture.md](../docs/architecture.md).

## License

MIT License - See LICENSE file in project root.

---

**Project Context:** This edge inference engine was developed as part of a submission to DND's Polar Paradigms 2045 contest, exploring edge computing approaches for Arctic and remote operations where bandwidth and connectivity constraints are significant operational factors.
