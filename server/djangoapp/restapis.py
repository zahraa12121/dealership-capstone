import os
import requests
from urllib.parse import quote
from dotenv import load_dotenv

load_dotenv()

backend_url = os.getenv('backend_url', 'http://localhost:3030').strip().rstrip('/')
sentiment_analyzer_url = os.getenv(
    'sentiment_analyzer_url', 'http://localhost:5050/'
).strip().rstrip('/') + '/'

def get_request(endpoint, **kwargs):
    try:
        response = requests.get(
            backend_url + endpoint,
            params=kwargs or None,
            timeout=10
        )
        response.raise_for_status()
        return response.json()
    except (requests.RequestException, ValueError) as exc:
        print('Backend GET error:', exc)
        return None

def analyze_review_sentiments(text):
    try:
        response = requests.get(
            sentiment_analyzer_url + 'analyze/' + quote(str(text), safe=''),
            timeout=10
        )
        response.raise_for_status()
        return response.json()
    except (requests.RequestException, ValueError) as exc:
        print('Sentiment service error:', exc)
        return {'sentiment': 'neutral'}

def post_review(data_dict):
    try:
        response = requests.post(
            backend_url + '/insert_review',
            json=data_dict,
            timeout=10
        )
        response.raise_for_status()
        return response.json()
    except (requests.RequestException, ValueError) as exc:
        print('Backend POST error:', exc)
        return None
