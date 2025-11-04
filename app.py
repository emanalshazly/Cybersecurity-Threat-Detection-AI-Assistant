"""
Unified Cybersecurity Threat Detection AI Assistant API
Integrates: Phishing Detection, DDoS Detection, LLM Prompt Attack Detection, and Chatbot
"""
import pickle
from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
import numpy as np
import re
from urllib.parse import urlparse
import requests
from bs4 import BeautifulSoup
import whois
from datetime import datetime
import sys
from pathlib import Path
import logging

# Add config directory to path
sys.path.append(str(Path(__file__).parent))
from config.config import (
    PHISHING_MODEL_PATH,
    LLM_ATTACK_MODEL_PATH,
    SENTENCE_EMBEDDING_MODEL_PATH,
    OPENPAGERANK_API_KEY,
    REQUEST_TIMEOUT,
    SECRET_KEY,
    DEBUG_MODE,
    API_HOST,
    API_PORT,
    SENTENCE_TRANSFORMER_MODEL
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# --- Initialize Flask App ---
app = Flask(__name__, template_folder='templates', static_folder='static')
app.config['SECRET_KEY'] = SECRET_KEY
CORS(app)

# --- Load Models ---
phishing_model = None
llm_attack_classifier = None
llm_embedding_model = None

try:
    if PHISHING_MODEL_PATH.exists():
        with open(PHISHING_MODEL_PATH, 'rb') as f:
            phishing_model = pickle.load(f)
        logger.info(f"Phishing model loaded from {PHISHING_MODEL_PATH}")
    else:
        logger.warning(f"Phishing model not found at {PHISHING_MODEL_PATH}")
except Exception as e:
    logger.error(f"Error loading phishing model: {e}")

try:
    if LLM_ATTACK_MODEL_PATH.exists() and SENTENCE_EMBEDDING_MODEL_PATH.exists():
        import joblib
        llm_attack_classifier = joblib.load(LLM_ATTACK_MODEL_PATH)
        llm_embedding_model = joblib.load(SENTENCE_EMBEDDING_MODEL_PATH)
        logger.info("LLM attack detection models loaded")
    else:
        logger.warning("LLM attack detection models not found")
except Exception as e:
    logger.error(f"Error loading LLM attack models: {e}")


# ==========================================
# Phishing Detection Functions
# ==========================================

def get_domain_from_url(url):
    """Extracts the domain name from a URL."""
    try:
        return urlparse(url).netloc
    except Exception:
        return ''


def get_domain_in_title(url, domain):
    """Checks if the domain is present in the page title."""
    try:
        response = requests.get(url, timeout=REQUEST_TIMEOUT)
        soup = BeautifulSoup(response.text, 'html.parser')
        title = soup.title.string.lower() if soup.title and soup.title.string else ''
        return 1 if domain.lower() in title else 0
    except Exception as e:
        logger.debug(f"Error checking domain in title: {e}")
        return 1


def get_ratio_digits_url(url):
    """Calculates the ratio of digits to total characters in the URL."""
    digits = sum(c.isdigit() for c in url)
    total_len = len(url)
    return digits / total_len if total_len > 0 else 0


def get_phish_hints(url):
    """Counts the occurrences of common phishing-related keywords in the URL."""
    hints = ['login', 'secure', 'account', 'update', 'verify', 'signin', 'banking']
    count = 0
    for hint in hints:
        if hint in url.lower():
            count += 1
    return count


def get_google_index(url):
    """Checks if the URL is indexed by Google."""
    try:
        query = f"site:{url}"
        headers = {'User-Agent': 'Mozilla/5.0'}
        response = requests.get(f"https://www.google.com/search?q={query}", headers=headers, timeout=REQUEST_TIMEOUT)
        return 0 if "did not match any documents" in response.text or "no results found" in response.text else 1
    except Exception as e:
        logger.debug(f"Error checking Google index: {e}")
        return 0


def get_ip(domain):
    """Checks if the domain is an IP address."""
    ip_pattern = re.compile(r"^\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}$")
    return 1 if ip_pattern.match(domain) else 0


def get_length_url(url):
    """Returns the total length of the URL."""
    return len(url)


def get_domain_age(domain):
    """Calculates the age of the domain in days."""
    try:
        domain_info = whois.whois(domain)
        creation_date = domain_info.creation_date
        if isinstance(creation_date, list):
            creation_date = creation_date[0]
        if creation_date:
            age = (datetime.now() - creation_date).days
            return age
        return -1
    except Exception:
        return -1


def get_https_token(url):
    """Checks if 'https' is part of the domain name itself."""
    domain = get_domain_from_url(url)
    return 1 if 'https' in domain.lower() else 0


def get_page_rank(domain):
    """Fetches the page rank for a domain using OpenPageRank API."""
    try:
        if not OPENPAGERANK_API_KEY:
            return 1.0
        headers = {'API-OPR': OPENPAGERANK_API_KEY}
        response = requests.get(
            f"https://openpagerank.com/api/v1.0/getPageRank?domains[]={domain}",
            headers=headers,
            timeout=REQUEST_TIMEOUT
        )
        data = response.json()
        if "response" in data and len(data["response"]) > 0:
            rank_data = data["response"][0]
            return float(rank_data.get("page_rank_decimal", 1.0))
        return 1.0
    except Exception as e:
        logger.debug(f"Error fetching PageRank: {e}")
        return 1.0


# ==========================================
# API Endpoints
# ==========================================

@app.route('/')
def index():
    """Serve the main dashboard page."""
    return render_template('dashboard.html')


@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint."""
    return jsonify({
        'status': 'healthy',
        'models': {
            'phishing': phishing_model is not None,
            'llm_attack': llm_attack_classifier is not None,
        }
    })


@app.route('/api/detect/phishing', methods=['POST'])
def detect_phishing():
    """Detect if a URL is phishing or legitimate."""
    if not phishing_model:
        return jsonify({'error': 'Phishing model is not loaded'}), 500

    data = request.get_json()
    if not data or 'url' not in data:
        return jsonify({'error': 'URL not provided in request body'}), 400

    url = data['url']
    domain = get_domain_from_url(url)

    if not domain:
        return jsonify({'error': 'Could not parse a valid domain from the URL'}), 400

    try:
        # Extract features
        features = {
            'domain_in_title': get_domain_in_title(url, domain),
            'ratio_digits_url': get_ratio_digits_url(url),
            'phish_hints': get_phish_hints(url),
            'google_index': get_google_index(url),
            'ip': get_ip(domain),
            'length_url': get_length_url(url),
            'domain_age': get_domain_age(domain),
            'https_token': get_https_token(url),
            'page_rank': get_page_rank(domain)
        }

        # Prepare feature vector
        feature_list = [
            features['domain_in_title'],
            features['ratio_digits_url'],
            features['phish_hints'],
            features['google_index'],
            features['ip'],
            features['length_url'],
            features['domain_age'],
            features['https_token'],
            features['page_rank']
        ]

        final_features = np.array(feature_list).reshape(1, -1)

        # Make prediction
        prediction = phishing_model.predict(final_features)
        prediction_proba = phishing_model.predict_proba(final_features)

        result_label = 'phishing' if prediction[0] == 1 else 'legitimate'
        confidence = float(prediction_proba[0][prediction[0]])

        response = {
            'url': url,
            'prediction': result_label,
            'confidence': f"{confidence:.2f}",
            'risk_level': 'high' if confidence > 0.8 else 'medium' if confidence > 0.5 else 'low',
            'features': features
        }

        return jsonify(response)
    except Exception as e:
        logger.error(f"Error in phishing detection: {e}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/detect/llm-attack', methods=['POST'])
def detect_llm_attack():
    """Detect if a prompt is a malicious LLM attack."""
    if not llm_attack_classifier or not llm_embedding_model:
        return jsonify({'error': 'LLM attack detection models are not loaded'}), 500

    data = request.get_json()
    if not data or 'prompt' not in data:
        return jsonify({'error': 'Prompt not provided in request body'}), 400

    prompt = data['prompt']

    try:
        # Generate embedding
        embedding = llm_embedding_model.encode([prompt])

        # Predict
        prediction = llm_attack_classifier.predict(embedding)[0]
        proba = llm_attack_classifier.predict_proba(embedding)[0]

        result_label = 'malicious' if prediction == 1 else 'benign'
        confidence = float(proba[prediction])

        response = {
            'prompt': prompt,
            'prediction': result_label,
            'confidence': f"{confidence:.2f}",
            'risk_level': 'high' if confidence > 0.8 else 'medium' if confidence > 0.5 else 'low'
        }

        return jsonify(response)
    except Exception as e:
        logger.error(f"Error in LLM attack detection: {e}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/info', methods=['GET'])
def get_info():
    """Get information about the API."""
    return jsonify({
        'name': 'Cybersecurity Threat Detection AI Assistant',
        'version': '1.0.0',
        'description': 'Unified API for detecting phishing URLs, DDoS attacks, and malicious LLM prompts',
        'endpoints': {
            '/api/health': 'Health check',
            '/api/detect/phishing': 'Detect phishing URLs (POST)',
            '/api/detect/llm-attack': 'Detect malicious LLM prompts (POST)',
            '/api/info': 'API information (GET)'
        }
    })


# --- Run the App ---
if __name__ == '__main__':
    logger.info(f"Starting Unified Cybersecurity API on {API_HOST}:{API_PORT}")
    logger.info("Available models:")
    logger.info(f"  - Phishing Detection: {'✓' if phishing_model else '✗'}")
    logger.info(f"  - LLM Attack Detection: {'✓' if llm_attack_classifier else '✗'}")
    app.run(host=API_HOST, port=API_PORT, debug=DEBUG_MODE)
