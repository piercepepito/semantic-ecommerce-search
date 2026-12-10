from app.utils import preprocessing_cache

import pytest

from app.database import models

class TestPreprocessCreateCache:

    def test_valid_input(self):
        search_results = [
                    models.Products(id="550e8400-e29b-41d4-a716-446655440000", 
                                    name="ertiojngjkl",
                                    brand="adsfjbkdfsjhbk", 
                                    description="fgdbsfhijndjk",
                                    category="dfgsbjnkdfjnsk",
                                    attributes={
                                        "color":"dsjkdfsjnk"
                                    },
                                    price=30000,
                                    is_active=True,
                                    created_at="2026-10-29 21:28:39+00:00",
                                    update_at="2026-10-29 21:28:39+00:00"
                                    ),
                    models.Products(id="7c9e6679-7425-40de-944b-e07fc1f90ae7", 
                                    name="ertdfsgnbgjkl",
                                    brand="adsfjbkdfsjhbk", 
                                    description="fgdbsfbhjjndjk",
                                    category="dfgsbjnkdfjnsk",
                                    attributes={
                                        "color":"dsjkdfsjnk"
                                    },
                                    price=12000,
                                    is_active=True,
                                    created_at="2026-10-29 21:28:39+00:00",
                                    update_at="2026-10-29 21:28:39+00:00"
                                    )
                ]

        result = preprocessing_cache.preprocessing_create_cache(
                        search_results=search_results)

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