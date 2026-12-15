import pytest
from unittest.mock import patch, Mock

from app.services import search_products

from app.utils import preprocessing_cache
from app import config

from app.database.models import Products
from app.services import embedding

class TestHybridSearch:
    @patch('app.services.search_products.cache_service')
    def test_cache_retrieve(self, mock_cache_service,
                            preprocessing_create_cache_expected_result):
        search_query_mock = "a sample query"
        
        mock_cache_service.retrieve_cache.return_value = preprocessing_create_cache_expected_result
        
        mock_cache_service.create_cache.return_value = Mock()

        mock_session = Mock()

        results = search_products.hybrid_product_search(session=mock_session,
                                                        search_query=search_query_mock)
        
        expected_result = preprocessing_cache.preprocessing_retrieve_cache(preprocessing_create_cache_expected_result)
        assert results == expected_result

        mock_cache_service.retrieve_cache.assert_called_once_with(prefix=config.prefix_hybrid, 
                                                                  user_query=search_query_mock)
        
        preprocess_cache_data = preprocessing_cache.preprocessing_create_cache(expected_result)
        mock_cache_service.create_cache.assert_called_once_with(prefix=config.prefix_hybrid,
                                                                user_query=search_query_mock,
                                                                value=preprocess_cache_data,
                                                                ttl=config.ttl_cache)

    @patch('app.services.search_products.exact_keyword_search')
    @patch('app.services.search_products.semantic_search_product')
    @patch('app.services.search_products.cache_service')
    def test_no_cache_retrived(self, 
                               mock_cache_service, 
                               mock_semantic_search, 
                               mock_exact_search, 
                               preprocessing_cache_fixture):
        search_query_mock = "a sample query"
        mock_embedding_service = Mock(spec=embedding.EmbeddingService)
        
        mock_cache_service.retrieve_cache.return_value = None
        mock_cache_service.create_cache.return_value = Mock()

        mock_semantic_search.return_value = preprocessing_cache_fixture
        mock_exact_search.return_value = preprocessing_cache_fixture

        mock_session = Mock()

        results = search_products.hybrid_product_search(session=mock_session,
                                                        search_query=search_query_mock,
                                                        embedding_services=mock_embedding_service)

        assert len(results) > 0

        mock_semantic_search.assert_called_once_with(session=mock_session,
                                                search_query=search_query_mock,
                                                embedding_services=mock_embedding_service,
                                                model=Products)
        mock_exact_search.assert_called_once_with(session=mock_session,
                                            search_query=search_query_mock,
                                            model=Products)

        mock_cache_service.retrieve_cache.assert_called_once_with(prefix=config.prefix_hybrid,
                                                             user_query=search_query_mock)
        
        preprocess_cache_data = preprocessing_cache.preprocessing_create_cache(results)
        mock_cache_service.create_cache.assert_called_once_with(prefix=config.prefix_hybrid,
                                                           user_query=search_query_mock,
                                                           value= preprocess_cache_data,
                                                           ttl=config.ttl_cache)
        
    @patch('app.services.search_products.exact_keyword_search')
    @patch('app.services.search_products.semantic_search_product')
    @patch('app.services.search_products.cache_service')
    def test_no_results(self, 
                        mock_cache_service,
                        mock_semantic_search,
                        mock_exact_search):
        search_query_mock = "a sample search_query"

        mock_embedding = Mock(spec=embedding.EmbeddingService)

        mock_cache_service.retrieve_cache.return_value = None
        
        mock_semantic_search.return_value = []
        mock_exact_search.return_value = []

        mock_session = Mock()

        results = search_products.hybrid_product_search(session=mock_session,
                                                        search_query=search_query_mock,
                                                        embedding_services=mock_embedding)

        assert results == []

        mock_cache_service.create_cache.assert_not_called()

class TestFallbackSearch:
    @patch("app.services.search_products.Session")
    @patch("app.services.search_products.cache_service")
    def test_valid_search_inputs(self, mock_cache_service, mock_session, 
                                 preprocessing_cache_fixture):

        mock_cache_service.retrieve_cache.return_value = None

        mock_session.execute.return_value.scalars.return_value.all.return_value = preprocessing_cache_fixture

        results = search_products.fallback_product_search(session=mock_session,
                                                          model= Products)

        assert results == preprocessing_cache_fixture

        mock_cache_service.retrieve_cache.assert_called_once_with(prefix=config.prefix_fallback,
                                                                  user_query=config.fallback_search_query)


        preprocess_results = preprocessing_cache.preprocessing_create_cache(results)
        mock_cache_service.create_cache.assert_called_once_with(
            prefix=config.prefix_fallback,
            user_query=config.fallback_search_query,
            value=preprocess_results,
            ttl = config.ttl_cache
        )


        