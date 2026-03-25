"""Administration Django pour les recommandations"""

from django.contrib import admin
from .models import Movie, UserRating, Recommendation


@admin.register(Movie)
class MovieAdmin(admin.ModelAdmin):
    list_display = ['title', 'genre', 'year', 'rating']
    list_filter = ['genre', 'year']
    search_fields = ['title', 'description']
    ordering = ['-rating']


@admin.register(UserRating)
class UserRatingAdmin(admin.ModelAdmin):
    list_display = ['user', 'movie', 'rating', 'created_at']
    list_filter = ['rating', 'created_at']
    search_fields = ['user__username', 'movie__title']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(Recommendation)
class RecommendationAdmin(admin.ModelAdmin):
    list_display = ['user', 'movie', 'algorithm', 'score', 'created_at']
    list_filter = ['algorithm', 'created_at']
    search_fields = ['user__username', 'movie__title']
    readonly_fields = ['created_at']
