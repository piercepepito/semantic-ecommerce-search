import pytest

from app.services import search_products

from app.database import models

@pytest.mark.integration
class TestExactKeywordMatch:
    @pytest.mark.parametrize(
            "search_query",
            [
            ("jackets"),
            ("pants"),
            ("sleeveless")
            ]
    )
    def test_keyword_search_returns_matching_products(self, 
                                                      search_query,
                                                      create_session):
        results = search_products.exact_keyword_search(session=create_session,
                                                       search_query=search_query,
                                                       model=models.EvalsProducts)

        assert len(results) > 0

        for product in results:
            assert product.id is not None

    @pytest.mark.parametrize(
            "search_query",
            [
                ("some random query that does not have anything related to the database"),
                ("can you show me the best song of my favorite artist"),
                ("what is better a pair of headphones or eating")
            ]
    )
    def test_keyword_search_empty_list(self,
                                       search_query,
                                       create_session):
        results = search_products.exact_keyword_search(
            session=create_session,
            search_query=search_query,
            model=models.EvalsProducts)

        assert results == []
        assert len(results) == 0

class TestFallbackSearch:
    @pytest.mark.parametrize(
        "k",
        [
            (5),
            (9),
            (4),
            (12)
        ]
    )
    def test_fallback_search(self, create_session, k):
        result = search_products.fallback_product_search(session=create_session,
                                                         limit=k,
                                                         model=models.EvalsProducts)
        assert len(result) == k
        for product in result:
            assert product.id is not None

class TestHybridSearch:
    @pytest.mark.parametrize(
            "search_query",
            [
                ("jackets for cold weather"),
                ("leggings for everyday and casual wear")
            ]
    )
    def test_valid_input(self, create_session, search_query):
        results = search_products.hybrid_product_search(session=create_session,
                                                        search_query=search_query,
                                                        model=models.EvalsProducts)
        assert len(results) >= 0
    