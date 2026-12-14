from app.utils import preprocessing_cache

import pytest

from app.database import models

from app.schemas import products

class TestPreprocessCreateCache:
    def test_valid_input(self, preprocessing_cache_fixture,
                         preprocessing_create_cache_expected_result):
        result = preprocessing_cache.preprocessing_create_cache(
                        search_results=preprocessing_cache_fixture)

        assert result == preprocessing_create_cache_expected_result

class TestPreprocessingRetrieveCache:
    def test_valid_input(self, preprocessing_create_cache_expected_result):

        result = preprocessing_cache.preprocessing_retrieve_cache(preprocessing_create_cache_expected_result)

        expected_result = [
            products.ProductResponse.model_validate(product) 
            for product in result
        ]

        assert result == expected_result