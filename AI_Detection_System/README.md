# AI Object & Poster Detection System

A professional AI-powered detection system for identifying objects and posters in images and video streams using state-of-the-art computer vision and deep learning techniques.

## 🚀 Features

- **Advanced Object Detection**: YOLO-based real-time object detection
- **Poster Recognition**: Specialized poster and advertisement detection
- **Multi-format Support**: Images, videos, and live camera feeds
- **Web Interface**: User-friendly web application
- **REST API**: RESTful API for integration
- **Real-time Processing**: Live video stream analysis
- **Batch Processing**: Bulk image/video processing
- **Customizable Models**: Train custom detection models
- **Performance Analytics**: Detection accuracy metrics

## 🛠️ Technology Stack

- **Backend**: Python 3.8+, FastAPI
- **Computer Vision**: OpenCV, YOLO (Ultralytics)
- **Deep Learning**: PyTorch, TensorFlow
- **Web Framework**: HTML5, CSS3, JavaScript
- **Database**: SQLite/PostgreSQL
- **Deployment**: Docker, Gunicorn

## 📁 Project Structure

```
├── src/                    # Source code
│   ├── models/            # Detection models
│   ├── api/               # API endpoints
│   ├── detection/         # Core detection logic
│   ├── utils/             # Utility functions
│   └── preprocessing/     # Data preprocessing
├── web/                   # Web interface
│   ├── static/            # CSS, JS, images
│   └── templates/         # HTML templates
├── models/                # Pre-trained models
├── data/                  # Training/test data
│   ├── images/            # Sample images
│   └── annotations/       # Annotation files
├── config/                # Configuration files
├── scripts/               # Training/deployment scripts
├── tests/                 # Unit tests
└── outputs/               # Detection results
```

## 🚀 Quick Start

### Prerequisites

- Python 3.8 or higher ([Download Python](https://www.python.org/downloads/))
- pip package manager (included with Python)
- Git ([Download Git](https://git-scm.com/downloads/))

**⚠️ Important: Make sure Python is installed and added to your PATH environment variable.**

### Installation

1. **Install Python** (if not already installed):
   - Download from [python.org](https://www.python.org/downloads/)
   - During installation, check "Add Python to PATH"
   - Verify installation: Open Command Prompt and run `python --version`

2. **Clone or download this project**:
   - If you have this project in VS Code, you're ready to continue
   - Otherwise: `git clone <repository-url> && cd ai-detection-system`

3. **Create virtual environment** (recommended):
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate
```

4. **Install dependencies**:
```bash
pip install -r requirements.txt
```

5. **Download pre-trained models**:
```bash
python scripts/download_models.py
```

6. **Run the application**:
```bash
python src/main.py
```

7. **Open web interface**:
```
http://localhost:8000
```

## 🎯 Usage

### Web Interface
1. Navigate to `http://localhost:8000`
2. Upload an image or start webcam
3. Select detection type (objects/posters)
4. View results with bounding boxes and confidence scores

### API Usage
```python
import requests

# Detect objects in image
response = requests.post(
    'http://localhost:8000/api/detect',
    files={'image': open('image.jpg', 'rb')},
    data={'detection_type': 'objects'}
)
results = response.json()
```

### Command Line
```bash
python src/cli.py --input image.jpg --output results.json --type objects
```

## 🔧 Configuration

Edit `config/settings.yaml` to customize:
- Model parameters
- Detection thresholds
- Output formats
- Performance settings

## 🏋️ Training Custom Models

1. Prepare your dataset in YOLO format
2. Update `config/training.yaml`
3. Run training script:
```bash
python scripts/train_model.py --config config/training.yaml
```

## 📊 Performance Metrics

The system provides comprehensive metrics:
- Detection accuracy (mAP)
- Processing speed (FPS)
- Memory usage
- Model size optimization

## 🧪 Testing

Run the test suite:
```bash
python -m pytest tests/
```

## 🐳 Docker Deployment

```bash
docker build -t ai-detection-system .
docker run -p 8000:8000 ai-detection-system
```

## 📈 Roadmap

- [ ] Mobile app integration
- [ ] Cloud deployment support
- [ ] Advanced analytics dashboard
- [ ] Multi-language support
- [ ] Edge device optimization

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- YOLO developers for the detection framework
- OpenCV community
- PyTorch team
- Contributors and testers

## 📞 Support

For support, email support@example.com or create an issue on GitHub.