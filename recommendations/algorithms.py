"""
Moteur de Recommandation - Algorithmes
=====================================

Implémente:
1. Collaborative Filtering (User-Based & Item-Based)
2. Matrix Factorization (SVD)
"""

import numpy as np
from typing import Dict, List, Tuple, Set
from dataclasses import dataclass
from collections import defaultdict
import heapq


@dataclass
class UserRating:
    user_id: int
    item_id: int
    rating: float


class CollaborativeFilteringBasic:
    """User-Based Collaborative Filtering"""
    
    def __init__(self):
        self.ratings: Dict[int, Dict[int, float]] = defaultdict(dict)
    
    def add_rating(self, user_id: int, item_id: int, rating: float) -> None:
        self.ratings[user_id][item_id] = rating
    
    def _cosine_similarity(self, user1: int, user2: int) -> float:
        items1 = set(self.ratings[user1].keys())
        items2 = set(self.ratings[user2].keys())
        common = items1 & items2
        
        if not common:
            return 0.0
        
        dot = sum(self.ratings[user1][i] * self.ratings[user2][i] for i in common)
        norm1 = np.sqrt(sum(r**2 for r in self.ratings[user1].values()))
        norm2 = np.sqrt(sum(r**2 for r in self.ratings[user2].values()))
        
        if norm1 == 0 or norm2 == 0:
            return 0.0
        
        return dot / (norm1 * norm2)
    
    def recommend(self, user_id: int, k: int = 5, top_n: int = 5) -> List[int]:
        if user_id not in self.ratings:
            return []
        
        similarities = []
        for other_user in self.ratings:
            if other_user != user_id:
                sim = self._cosine_similarity(user_id, other_user)
                if sim > 0:
                    similarities.append((sim, other_user))
        
        similarities.sort(reverse=True)
        similar_users = [u for _, u in similarities[:k]]
        
        watched = set(self.ratings[user_id].keys())
        
        scores = defaultdict(float)
        for similar_user in similar_users:
            sim_score = self._cosine_similarity(user_id, similar_user)
            for item, rating in self.ratings[similar_user].items():
                if item not in watched:
                    scores[item] += sim_score * rating
        
        if not scores:
            return []
        
        return [item for item, _ in heapq.nlargest(top_n, scores.items(), key=lambda x: x[1])]


class CollaborativeFilteringOptimized:
    """Item-Based Collaborative Filtering (Optimized)"""
    
    def __init__(self, similarity_threshold: float = 0.1):
        self.user_ratings: Dict[int, Dict[int, float]] = defaultdict(dict)
        self.item_similarity_cache: Dict[int, Dict[int, float]] = {}
        self.similarity_threshold = similarity_threshold
    
    def add_rating(self, user_id: int, item_id: int, rating: float) -> None:
        self.user_ratings[user_id][item_id] = rating
    
    def _calculate_item_similarity(self, item1: int, item2: int) -> float:
        users1 = set(u for u, items in self.user_ratings.items() if item1 in items)
        users2 = set(u for u, items in self.user_ratings.items() if item2 in items)
        common = users1 & users2
        
        if not common:
            return 0.0
        
        r1 = [self.user_ratings[u][item1] for u in common]
        r2 = [self.user_ratings[u][item2] for u in common]
        
        dot = sum(a * b for a, b in zip(r1, r2))
        n1 = np.sqrt(sum(r**2 for r in r1))
        n2 = np.sqrt(sum(r**2 for r in r2))
        
        if n1 == 0 or n2 == 0:
            return 0.0
        
        return dot / (n1 * n2)
    
    def build_similarity_matrix(self) -> None:
        all_items = set()
        for items in self.user_ratings.values():
            all_items.update(items.keys())
        
        for item1 in all_items:
            self.item_similarity_cache[item1] = {}
            for item2 in all_items:
                if item1 != item2:
                    sim = self._calculate_item_similarity(item1, item2)
                    if sim >= self.similarity_threshold:
                        self.item_similarity_cache[item1][item2] = sim
    
    def recommend(self, user_id: int, top_n: int = 5) -> List[int]:
        if user_id not in self.user_ratings:
            return []
        
        liked_items = [
            item for item, rating in self.user_ratings[user_id].items()
            if rating >= 3.5
        ]
        
        if not liked_items:
            return []
        
        scores = defaultdict(float)
        watched = set(self.user_ratings[user_id].keys())
        
        for liked_item in liked_items:
            if liked_item in self.item_similarity_cache:
                for similar_item, similarity in self.item_similarity_cache[liked_item].items():
                    if similar_item not in watched:
                        scores[similar_item] += similarity * self.user_ratings[user_id][liked_item]
        
        if not scores:
            return []
        
        return [item for item, _ in heapq.nlargest(top_n, scores.items(), key=lambda x: x[1])]
