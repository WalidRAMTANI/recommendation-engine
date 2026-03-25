"""Tests unitaires pour les algorithmes de recommandation"""

import unittest
from recommendations.algorithms import (
    CollaborativeFilteringBasic,
    CollaborativeFilteringOptimized
)


class TestCollaborativeFiltering(unittest.TestCase):
    """Tests pour Collaborative Filtering"""
    
    def setUp(self):
        self.cf = CollaborativeFilteringBasic()
        
        self.cf.add_rating(1, 1, 5.0)
        self.cf.add_rating(1, 2, 4.0)
        self.cf.add_rating(1, 3, 4.5)
        
        self.cf.add_rating(2, 1, 5.0)
        self.cf.add_rating(2, 2, 4.0)
        self.cf.add_rating(2, 4, 3.5)
        
        self.cf.add_rating(3, 4, 5.0)
        self.cf.add_rating(3, 5, 4.0)
    
    def test_user_similarity(self):
        sim = self.cf._cosine_similarity(1, 2)
        self.assertGreater(sim, 0.0)
        self.assertLess(sim, 1.0)
        
        sim_diff = self.cf._cosine_similarity(1, 3)
        self.assertGreater(sim, sim_diff)
    
    def test_recommendations(self):
        recs = self.cf.recommend(user_id=1, k=1, top_n=1)
        
        self.assertGreater(len(recs), 0)
        self.assertIn(4, recs)
    
    def test_no_recommendations_for_unknown_user(self):
        recs = self.cf.recommend(user_id=999, k=5, top_n=5)
        self.assertEqual(len(recs), 0)


class TestCollaborativeFilteringOptimized(unittest.TestCase):
    """Tests pour la version optimisée"""
    
    def setUp(self):
        self.cf = CollaborativeFilteringOptimized()
        
        self.cf.add_rating(1, 1, 5.0)
        self.cf.add_rating(1, 2, 4.0)
        self.cf.add_rating(1, 3, 4.5)
        
        self.cf.add_rating(2, 1, 5.0)
        self.cf.add_rating(2, 2, 4.0)
        self.cf.add_rating(2, 4, 3.5)
        
        self.cf.add_rating(3, 4, 5.0)
        self.cf.add_rating(3, 5, 4.0)
        
        self.cf.build_similarity_matrix()
    
    def test_item_similarity_calculation(self):
        sim = self.cf._calculate_item_similarity(1, 2)
        self.assertGreater(sim, 0.0)
    
    def test_optimized_recommendations(self):
        recs = self.cf.recommend(user_id=1, top_n=3)
        self.assertGreater(len(recs), 0)
    
    def test_similarity_matrix_cache(self):
        self.assertGreater(len(self.cf.item_similarity_cache), 0)


if __name__ == '__main__':
    unittest.main()
