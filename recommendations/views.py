"""API REST pour le système de recommandation"""

from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from .models import Movie, UserRating, Recommendation
from .serializers import (
    MovieSerializer, UserRatingSerializer, 
    RecommendationSerializer
)
from .algorithms import CollaborativeFilteringOptimized


class MovieViewSet(viewsets.ModelViewSet):
    """API CRUD pour les films"""
    queryset = Movie.objects.all()
    serializer_class = MovieSerializer
    
    @action(detail=False, methods=['get'])
    def by_genre(self, request):
        genre = request.query_params.get('genre')
        if genre:
            movies = Movie.objects.filter(genre=genre)
            serializer = self.get_serializer(movies, many=True)
            return Response(serializer.data)
        return Response({'error': 'genre parameter required'}, status=400)


class UserRatingViewSet(viewsets.ModelViewSet):
    """API pour les évaluations utilisateurs"""
    serializer_class = UserRatingSerializer
    
    def get_queryset(self):
        return UserRating.objects.filter(user=self.request.user)
    
    def perform_create(self, serializer):
        serializer.save(user=self.request.user)
    
    @action(detail=False, methods=['get'])
    def my_ratings(self, request):
        ratings = self.get_queryset()
        serializer = self.get_serializer(ratings, many=True)
        return Response(serializer.data)


class RecommendationViewSet(viewsets.ReadOnlyModelViewSet):
    """API pour les recommandations"""
    serializer_class = RecommendationSerializer
    
    def get_queryset(self):
        return Recommendation.objects.filter(user=self.request.user)
    
    @action(detail=False, methods=['post'])
    def generate(self, request):
        user = request.user
        algorithm = request.data.get('algorithm', 'item_based')
        top_n = request.data.get('top_n', 5)
        
        cf = CollaborativeFilteringOptimized()
        
        for rating in UserRating.objects.all():
            cf.add_rating(rating.user.id, rating.movie.id, rating.rating)
        
        cf.build_similarity_matrix()
        
        if algorithm == 'item_based':
            recommended_ids = cf.recommend(user.id, top_n=top_n)
        else:
            recommended_ids = cf.recommend(user.id, top_n=top_n)
        
        for i, movie_id in enumerate(recommended_ids):
            try:
                movie = Movie.objects.get(id=movie_id)
                score = (top_n - i) / top_n
                
                Recommendation.objects.update_or_create(
                    user=user,
                    movie=movie,
                    algorithm=algorithm,
                    defaults={'score': score}
                )
            except Movie.DoesNotExist:
                pass
        
        recs = Recommendation.objects.filter(
            user=user, 
            algorithm=algorithm
        ).order_by('-score')[:top_n]
        
        serializer = self.get_serializer(recs, many=True)
        return Response(serializer.data)
