import json
import logging
from datetime import datetime
from django.http import JsonResponse
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.models import User
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.db import IntegrityError
from . import restapis
from .models import CarMake, CarModel

logger = logging.getLogger(__name__)

def read_json(request):
    try:
        return json.loads(request.body.decode('utf-8') or '{}')
    except (ValueError, UnicodeDecodeError):
        return {}

@csrf_exempt
@require_http_methods(["POST"])
def login_user(request):
    data = read_json(request)
    username = data.get('userName') or data.get('username') or ''
    password = data.get('password') or ''
    user = authenticate(request, username=username, password=password)
    if user is not None:
        login(request, user)
        return JsonResponse({
            'userName': username,
            'status': 'Authenticated',
            'firstName': user.first_name,
            'lastName': user.last_name
        })
    return JsonResponse({'userName': username, 'status': 'Invalid credentials'}, status=401)

@csrf_exempt
def logout_request(request):
    logout(request)
    return JsonResponse({'status': 'Logged out'})

@csrf_exempt
@require_http_methods(["POST"])
def registration(request):
    data = read_json(request)
    username = (data.get('userName') or data.get('username') or '').strip()
    password = data.get('password') or ''
    first_name = (data.get('firstName') or data.get('first_name') or '').strip()
    last_name = (data.get('lastName') or data.get('last_name') or '').strip()
    email = (data.get('email') or '').strip()

    if not username or not password:
        return JsonResponse({'status': 'Error', 'message': 'Username and password are required'}, status=400)
    if User.objects.filter(username=username).exists():
        return JsonResponse({'status': 'Error', 'message': 'Username already exists'}, status=409)
    try:
        user = User.objects.create_user(
            username=username, password=password, email=email,
            first_name=first_name, last_name=last_name
        )
        login(request, user)
        return JsonResponse({'status': 'Authenticated', 'userName': user.username})
    except IntegrityError:
        return JsonResponse({'status': 'Error', 'message': 'Could not create user'}, status=400)

def get_dealerships(request, state=None):
    endpoint = '/fetchDealers' if not state or state.lower() == 'all' else '/fetchDealers/' + state
    dealers = restapis.get_request(endpoint)
    if dealers is None:
        return JsonResponse({'status': 503, 'dealers': [], 'message': 'Dealer service unavailable'})
    return JsonResponse({'status': 200, 'dealers': dealers})

def get_dealer_reviews(request, dealer_id):
    reviews = restapis.get_request(f'/fetchReviews/dealer/{dealer_id}')
    if reviews is None:
        return JsonResponse({'status': 503, 'reviews': []})
    for review in reviews:
        sentiment = restapis.analyze_review_sentiments(review.get('review', ''))
        review['sentiment'] = sentiment.get('sentiment', 'neutral') if sentiment else 'neutral'
    return JsonResponse({'status': 200, 'reviews': reviews})

def get_dealer_details(request, dealer_id):
    dealer = restapis.get_request(f'/fetchDealer/{dealer_id}')
    if dealer is None:
        return JsonResponse({'status': 503, 'dealer': []})
    return JsonResponse({'status': 200, 'dealer': dealer})

@csrf_exempt
@require_http_methods(["POST"])
def add_review(request):
    if not request.user.is_authenticated:
        return JsonResponse({'status': 401, 'message': 'Please log in first'}, status=401)
    data = read_json(request)
    required = ['name', 'dealership', 'review', 'purchase_date', 'car_make', 'car_model', 'car_year']
    if any(data.get(field) in (None, '') for field in required):
        return JsonResponse({'status': 400, 'message': 'All review fields are required'}, status=400)
    try:
        data['dealership'] = int(data['dealership'])
        data['car_year'] = int(data['car_year'])
    except (TypeError, ValueError):
        return JsonResponse({'status': 400, 'message': 'Invalid dealer or car year'}, status=400)
    result = restapis.post_review(data)
    if result is None:
        return JsonResponse({'status': 502, 'message': 'Could not save review'}, status=502)
    return JsonResponse({'status': 200, 'review': result})

def get_cars(request):
    models = CarModel.objects.select_related('car_make').all().order_by('car_make__name', 'name')
    cars = [{
        'CarMake': item.car_make.name,
        'CarModel': item.name,
        'Year': item.year,
        'Type': item.type
    } for item in models]
    return JsonResponse({'status': 200, 'CarModels': cars})
