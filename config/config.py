"""
Configuration management for Cybersecurity Threat Detection AI Assistant
"""
import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Base directory
BASE_DIR = Path(__file__).resolve().parent.parent

# API Configuration
API_HOST = os.getenv('API_HOST', '0.0.0.0')
API_PORT = int(os.getenv('API_PORT', 5000))
DEBUG_MODE = os.getenv('DEBUG_MODE', 'False').lower() == 'true'

# Model Paths
MODELS_DIR = BASE_DIR / 'models'
PHISHING_MODEL_PATH = MODELS_DIR / 'phishing_model.pkl'
DDOS_MODEL_PATH = MODELS_DIR / 'ddos_model.pkl'
LLM_ATTACK_MODEL_PATH = MODELS_DIR / 'llm_injection_detector_model_final.pkl'
SENTENCE_EMBEDDING_MODEL_PATH = MODELS_DIR / 'sentence_embedding_model.pkl'

# Pinecone Configuration (for RAG chatbot)
PINECONE_API_KEY = os.getenv('PINECONE_API_KEY', '')
PINECONE_INDEX_NAME = os.getenv('PINECONE_INDEX_NAME', 'cyber')
PINECONE_NAMESPACE = os.getenv('PINECONE_NAMESPACE', 'cyber-namespace')

# OpenPageRank API Key (for phishing detection)
OPENPAGERANK_API_KEY = os.getenv('OPENPAGERANK_API_KEY', '')

# Hugging Face Configuration
HF_EMBEDDING_MODEL = os.getenv('HF_EMBEDDING_MODEL', 'intfloat/e5-large')
HF_LLM_MODEL = os.getenv('HF_LLM_MODEL', 'google/flan-t5-small')

# Sentence Transformer Model
SENTENCE_TRANSFORMER_MODEL = os.getenv('SENTENCE_TRANSFORMER_MODEL', 'all-MiniLM-L6-v2')

# Request Timeouts
REQUEST_TIMEOUT = int(os.getenv('REQUEST_TIMEOUT', 5))

# Logging Configuration
LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
LOG_FILE = BASE_DIR / 'logs' / 'app.log'

# Security
SECRET_KEY = os.getenv('SECRET_KEY', 'change-this-in-production')

# Create necessary directories
MODELS_DIR.mkdir(exist_ok=True)
(BASE_DIR / 'logs').mkdir(exist_ok=True)
