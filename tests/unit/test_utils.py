from app.utils import preprocessing_cache

import pytest

from app.database import models

class TestPreprocessCreateCache:
    def test_valid_input(self, preprocessing_cache_fixture):
        result = preprocessing_cache.preprocessing_create_cache(
                        search_results=preprocessing_cache_fixture)

        expected_result = [
            {'name': 'ertiojngjkl', 'brand': 'adsfjbkdfsjhbk', 
             'description': 'fgdbsfhijndjk', 'category': 'dfgsbjnkdfjnsk', 
             'attributes': 
                {'color': 'dsjkdfsjnk'}, 
            'price': 30000.0, 
            'id': '550e8400-e29b-41d4-a716-446655440000', 
            'is_active': True, 
            'created_at': '2026-10-29T21:28:39Z'}, 
            {'name': 'ertdfsgnbgjkl', 'brand': 'adsfjbkdfsjhbk', 
             'description': 'fgdbsfbhjjndjk', 'category': 'dfgsbjnkdfjnsk', 
             'attributes': {'color': 'dsjkdfsjnk'}, 
             'price': 12000.0, 
             'id': '7c9e6679-7425-40de-944b-e07fc1f90ae7', 
             'is_active': True, 
             'created_at': '2026-10-29T21:28:39Z'}]

        assert result == expected_result