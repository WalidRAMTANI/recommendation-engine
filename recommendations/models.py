"""Modèles Django pour le système de recommandation"""

from django.db import models
from django.contrib.auth.models import User


class Movie(models.Model):
    """Modèle pour les films"""
    title = models.CharField(max_length=255, unique=True)
    description = models.TextField(blank=True)
    genre = models.CharField(max_length=100)
    year = models.IntegerField()
    rating = models.FloatField(default=0.0, help_text="Note moyenne")
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-rating']
        indexes = [
            models.Index(fields=['genre']),
            models.Index(fields=['year']),
        ]
    
    def __str__(self):
        return f"{self.title} ({self.year})"


class UserRating(models.Model):
    """Modèle pour les évaluations utilisateurs"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='ratings')
    movie = models.ForeignKey(Movie, on_delete=models.CASCADE, related_name='user_ratings')
    rating = models.FloatField(choices=[(i/2, f"{i/2}") for i in range(0, 11)])  # 0.0 à 5.0
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        unique_together = ('user', 'movie')
        indexes = [
            models.Index(fields=['user', 'movie']),
            models.Index(fields=['rating']),
        ]
    
    def __str__(self):
        return f"{self.user.username} -> {self.movie.title}: {self.rating}/5"


class Recommendation(models.Model):
    """Modèle pour stocker les recommandations en cache"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='recommendations')
    movie = models.ForeignKey(Movie, on_delete=models.CASCADE)
    score = models.FloatField(help_text="Score de recommandation")
    algorithm = models.CharField(
        max_length=50,
        choices=[
            ('user_based', 'User-Based CF'),
            ('item_based', 'Item-Based CF'),
            ('hybrid', 'Hybrid'),
        ]
    )
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ('user', 'movie', 'algorithm')
        indexes = [
            models.Index(fields=['user', 'algorithm']),
            models.Index(fields=['algorithm', 'score']),
        ]
    
    def __str__(self):
        return f"Rec: {self.user.username} -> {self.movie.title} ({self.score})"
