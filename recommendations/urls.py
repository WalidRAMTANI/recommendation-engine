"""URLs pour l'API de recommandation"""

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import MovieViewSet, UserRatingViewSet, RecommendationViewSet

router = DefaultRouter()
router.register(r'movies', MovieViewSet, basename='movie')
router.register(r'ratings', UserRatingViewSet, basename='rating')
router.register(r'recommendations', RecommendationViewSet, basename='recommendation')

urlpatterns = [
    path('', include(router.urls)),
]
