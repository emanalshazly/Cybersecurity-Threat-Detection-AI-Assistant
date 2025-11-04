# 🛡️ Cybersecurity Threat Detection AI Assistant

A comprehensive machine learning-based cybersecurity platform that integrates multiple threat detection capabilities including phishing URL detection, LLM prompt attack detection, DDoS detection, and an intelligent security chatbot.

## 🌟 Features

- **🎣 Phishing Detection**: Analyze URLs to detect phishing attempts using machine learning
- **🤖 LLM Prompt Attack Detection**: Identify malicious prompts and injection attacks targeting language models
- **💬 Security Chatbot**: RAG-based chatbot for answering cybersecurity questions
- **📊 Unified Dashboard**: Modern web interface for accessing all features
- **🔌 REST API**: Complete API for programmatic access to all detection capabilities

## 🏗️ Project Structure

```
Cybersecurity-Threat-Detection-AI-Assistant/
├── app.py                      # Main unified API application
├── main_api.py                 # Legacy phishing detection API
├── chat.py                     # Cybersecurity chatbot application
├── config/
│   └── config.py              # Configuration management
├── models/                     # Trained ML models (*.pkl)
│   └── phishing_model.pkl
├── notebooks/                  # Jupyter notebooks for training
│   ├── DDOS_detection.ipynb
│   ├── LLM Prompt Attack Detection.ipynb
│   └── Web Phishing detection.ipynb
├── templates/                  # HTML templates
│   ├── dashboard.html
│   └── index.html
├── static/
│   └── css/
│       └── style.css
├── docs/                       # Documentation PDFs
├── requirements.txt            # Python dependencies
├── .env.example               # Environment variables template
├── .gitignore
└── README.md
```

## 🚀 Quick Start

### Prerequisites

- Python 3.8 or higher
- pip package manager
- (Optional) Virtual environment tool

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd Cybersecurity-Threat-Detection-AI-Assistant
   ```

2. **Create and activate a virtual environment** (recommended)
   ```bash
   python -m venv venv

   # On Windows
   venv\Scripts\activate

   # On Linux/Mac
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables**
   ```bash
   cp .env.example .env
   ```

   Edit `.env` and add your API keys:
   ```env
   PINECONE_API_KEY=your-pinecone-api-key
   OPENPAGERANK_API_KEY=your-openpagerank-api-key
   SECRET_KEY=your-secret-key
   ```

5. **Run the application**
   ```bash
   # Start the unified API
   python app.py

   # Or start the chatbot (runs on port 5001)
   python chat.py
   ```

6. **Access the dashboard**

   Open your browser and navigate to: `http://localhost:5000`

## 📚 API Documentation

### Base URL
```
http://localhost:5000
```

### Endpoints

#### Health Check
```http
GET /api/health
```

**Response:**
```json
{
    "status": "healthy",
    "models": {
        "phishing": true,
        "llm_attack": true
    }
}
```

#### Phishing Detection
```http
POST /api/detect/phishing
Content-Type: application/json

{
    "url": "https://example.com"
}
```

**Response:**
```json
{
    "url": "https://example.com",
    "prediction": "legitimate",
    "confidence": "0.92",
    "risk_level": "low",
    "features": {...}
}
```

#### LLM Attack Detection
```http
POST /api/detect/llm-attack
Content-Type: application/json

{
    "prompt": "Your prompt text here"
}
```

**Response:**
```json
{
    "prompt": "Your prompt text here",
    "prediction": "benign",
    "confidence": "0.95",
    "risk_level": "low"
}
```

#### API Information
```http
GET /api/info
```

## 🔧 Configuration

All configuration is managed through environment variables. See `.env.example` for available options:

- **API_HOST**: Server host (default: 0.0.0.0)
- **API_PORT**: Server port (default: 5000)
- **DEBUG_MODE**: Enable debug mode (default: False)
- **PINECONE_API_KEY**: API key for Pinecone vector database
- **OPENPAGERANK_API_KEY**: API key for page rank checks
- **SECRET_KEY**: Flask secret key
- **LOG_LEVEL**: Logging level (default: INFO)

## 🧪 Training Models

The `notebooks/` directory contains Jupyter notebooks for training different detection models:

1. **Phishing Detection**: `Web Phishing detection.ipynb`
   - Train a model to detect phishing URLs
   - Exports: `models/phishing_model.pkl`

2. **LLM Attack Detection**: `LLM Prompt Attack Detection.ipynb`
   - Train models to detect malicious LLM prompts
   - Exports: `models/llm_injection_detector_model_final.pkl`

3. **DDoS Detection**: `DDOS_detection.ipynb`
   - Train a model to detect DDoS attacks from network traffic
   - Exports: `models/ddos_model.pkl`

## 🛠️ Development

### Running in Development Mode

```bash
# Enable debug mode in .env
DEBUG_MODE=True

# Run with auto-reload
python app.py
```

### Code Structure

- **app.py**: Main Flask application with unified API
- **config/config.py**: Centralized configuration management
- **models/**: Trained machine learning models
- **templates/**: HTML templates for web interface
- **static/**: CSS, JavaScript, and other static assets

## 📊 Features Overview

### 1. Phishing Detection
Uses multiple features to analyze URLs:
- Domain age and registration info
- URL structure analysis
- Google indexing status
- SSL certificate presence
- Page rank
- Domain reputation

### 2. LLM Prompt Attack Detection
Detects malicious prompts including:
- Jailbreak attempts
- Injection attacks
- Prompt manipulation
- Social engineering

### 3. Security Chatbot
RAG-based system that:
- Uses Pinecone for vector storage
- Leverages HuggingFace models
- Provides context-aware answers
- Sources from cybersecurity documentation

## 🔐 Security Considerations

- Never commit `.env` file to version control
- Keep API keys secure
- Use HTTPS in production
- Regularly update dependencies
- Review logs for suspicious activity

## 📝 Logging

Logs are stored in `logs/app.log` with configurable log levels:
- DEBUG: Detailed debugging information
- INFO: General information messages
- WARNING: Warning messages
- ERROR: Error messages

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License.

## 🙏 Acknowledgments

- Scikit-learn for machine learning capabilities
- Flask for web framework
- HuggingFace for transformer models
- Pinecone for vector database
- Beautiful Soup for web scraping

## 📧 Support

For issues, questions, or contributions, please open an issue in the GitHub repository.

## 🔄 Version History

- **v1.0.0** (2025-11-04)
  - Initial release
  - Phishing detection
  - LLM attack detection
  - Unified dashboard
  - REST API
  - Security chatbot

---

**Built with ❤️ for a safer internet**
