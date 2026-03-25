"""Serializers pour l'API REST"""

from rest_framework import serializers
from .models import Movie, UserRating, Recommendation


class MovieSerializer(serializers.ModelSerializer):
    class Meta:
        model = Movie
        fields = ['id', 'title', 'description', 'genre', 'year', 'rating']


class UserRatingSerializer(serializers.ModelSerializer):
    movie_title = serializers.CharField(source='movie.title', read_only=True)
    
    class Meta:
        model = UserRating
        fields = ['id', 'movie', 'movie_title', 'rating', 'created_at']
        read_only_fields = ['created_at']


class RecommendationSerializer(serializers.ModelSerializer):
    movie_title = serializers.CharField(source='movie.title', read_only=True)
    movie_genre = serializers.CharField(source='movie.genre', read_only=True)
    
    class Meta:
        model = Recommendation
        fields = ['id', 'movie', 'movie_title', 'movie_genre', 'score', 'algorithm']
