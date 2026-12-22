import json
from urllib.parse import quote

import requests
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.db import IntegrityError
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

from .models import CarModel
from .populate import initiate
from .restapis import (
    get_request, post_review, analyze_review_sentiments
)


@csrf_exempt
@require_POST
def login_user(request):
    data = json.loads(request.body)
    user = authenticate(
        request,
        username=data.get('userName'),
        password=data.get('password')
    )
    if user is not None:
        login(request, user)
        return JsonResponse({
            'userName': user.username,
            'status': 'Authenticated',
            'firstName': user.first_name,
            'lastName': user.last_name,
        })
    return JsonResponse({
        'userName': data.get('userName', ''),
        'status': 'Authentication failed',
    }, status=401)


def logout_request(request):
    logout(request)
    return JsonResponse({'userName': ''})


@csrf_exempt
@require_POST
def registration(request):
    data = json.loads(request.body)
    required = [
        'userName', 'password', 'firstName', 'lastName', 'email'
    ]
    if not all(data.get(key) for key in required):
        return JsonResponse({
            'status': 'All fields are required'
        }, status=400)

    try:
        user = User.objects.create_user(
            username=data['userName'],
            password=data['password'],
            first_name=data['firstName'],
            last_name=data['lastName'],
            email=data['email'],
        )
    except IntegrityError:
        return JsonResponse({
            'status': 'Already Registered'
        }, status=409)

    login(request, user)
    return JsonResponse({
        'userName': user.username,
        'status': 'Authenticated',
        'firstName': user.first_name,
        'lastName': user.last_name,
    })


def get_cars(request):
    initiate()
    cars = CarModel.objects.select_related('car_make')
    return JsonResponse({
        'CarModels': [
            {'CarModel': car.name, 'CarMake': car.car_make.name}
            for car in cars
        ]
    })


def get_dealerships(request, state='All'):
    endpoint = 'fetchDealers'
    if state != 'All':
        endpoint += '/' + quote(state, safe='')
    try:
        return JsonResponse({
            'status': 200,
            'dealers': get_request(endpoint),
        })
    except requests.RequestException:
        return JsonResponse({'status': 502}, status=502)


def get_dealer_details(request, dealer_id):
    try:
        return JsonResponse({
            'status': 200,
            'dealer': get_request(f'fetchDealer/{dealer_id}'),
        })
    except requests.RequestException:
        return JsonResponse({'status': 502}, status=502)


def get_dealer_reviews(request, dealer_id):
    try:
        reviews = get_request(f'fetchReviews/dealer/{dealer_id}')
        for review in reviews:
            try:
                result = analyze_review_sentiments(review['review'])
                review['sentiment'] = result['sentiment']
            except requests.RequestException:
                review['sentiment'] = 'unavailable'
        return JsonResponse({'status': 200, 'reviews': reviews})
    except requests.RequestException:
        return JsonResponse({'status': 502}, status=502)


@csrf_exempt
@require_POST
def add_review(request):
    if not request.user.is_authenticated:
        return JsonResponse({'status': 403}, status=403)

    data = json.loads(request.body)
    data['name'] = (
        request.user.get_full_name() or request.user.username
    )
    try:
        review = post_review(data)
        return JsonResponse({'status': 200, 'review': review})
    except requests.RequestException:
        return JsonResponse({'status': 502}, status=502)
