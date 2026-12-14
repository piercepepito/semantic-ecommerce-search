import pytest

import random
import math

from app.services.search_products import semantic_search_product, hybrid_product_search
from app.cache.redis_client import redis_cache
from app.cache.cache_service import create_cache
from app.services import cache_services
from app.utils import preprocessing_cache

from app import config

from tests.evals import metrics

from app.database.models import EvalsProducts
from uuid import UUID
from app import config

from statistics import mean, median
import time

class TestSemanticSearchEval:
    def test_eval_performance(self,
                              create_session):
        """
        Evals by taking the Recall, Precision, and MRR to check on the 
        performance of the semantic search engine
        """
        eval_set = [
            ("A sleeveless shirt for everyday casual or summer wear",
            [
                UUID("b649cc99-b377-4bb2-9759-2d28ff8630f2"),
                UUID("2fa44a10-3c84-46ea-9bbd-c9ab731373b3"),
                UUID("f69a897f-bb43-4ee8-8477-2bc5a3fd5229"),
                UUID("14cb05ce-9f2d-4f5e-8704-2c09c660e34c"),
                UUID("8a15bb10-1a4e-48c9-a9c4-be11b82a8e04"),
                UUID("886aaa62-5888-4fe6-8629-2391b16edc22")
            ]
            ),
            ("A jacket suitable for cold weather",
            [
                UUID("5b016c9f-7146-465c-9907-d9f34575848a"),
                UUID("b49148b7-2169-4530-b42e-b62ce1153f4d"),
                UUID("00b3a155-662d-4537-aabb-552908c1cc99"),
                UUID("0aaf29bd-efc5-4d42-9827-1787c6a944b9")
            ]
            ),
            ("Casual and everyday wear for jeans, leggings, or trousers for men and women",
             [
                UUID("eec31101-7bf8-47a6-8607-4193cadbe13f"),
                UUID("6e7eacea-164d-4bbb-89ba-8366e92a8758"),
                UUID("cbcc5247-03c6-471a-8460-27699f5dc28e"),
                UUID("cc1cddcf-400b-412d-8d02-591de1a6f832"),
                UUID("0f87c2b1-67fa-423d-85a1-9ca0d618a8c3")
             ]

            )
        ]
        mrr_results = []
        precision_results = []
        recall_results = []
        for search_query, expected_uuids in eval_set:
            product_list = semantic_search_product(search_query=search_query,
                                                model= EvalsProducts,
                                                threshold=0.5,
                                                session=create_session)
            k=len(product_list)

            recall = metrics.compute_recall(products=product_list,
                                            expected_ids=expected_uuids)
            recall_results.append(recall)
            
            precision = metrics.compute_precision(products=product_list,
                                            expected_ids=expected_uuids,
                                            k=k)
            precision_results.append(precision)
            
            mrr = metrics.compute_mrr(products=product_list,
                                    expected_ids=expected_uuids)
            mrr_results.append(mrr)


        print(f"""
        Recall:{round(mean(recall_results),2)}
        Precision:{round(mean(precision_results),2)}
        MRR:{round(mean(mrr_results), 2)}
        """)

        assert 0 < mean(recall_results) < 1
        assert 0 < mean(precision_results) < 1
        assert 0 < mean(mrr_results) < 1

class TestHybridSearch:
    def test_eval_performance(self,
                              create_session):
        """
        Evals by taking the Recall, Precision, and MRR to check on the 
        performance of the semantic search engine
        """
        eval_set = [
            ("A sleeveless shirt for everyday casual or summer wear",
            [
                UUID("b649cc99-b377-4bb2-9759-2d28ff8630f2"),
                UUID("2fa44a10-3c84-46ea-9bbd-c9ab731373b3"),
                UUID("f69a897f-bb43-4ee8-8477-2bc5a3fd5229"),
                UUID("14cb05ce-9f2d-4f5e-8704-2c09c660e34c"),
                UUID("8a15bb10-1a4e-48c9-a9c4-be11b82a8e04"),
                UUID("886aaa62-5888-4fe6-8629-2391b16edc22")
            ]
            ),
            ("A jacket suitable for cold weather",
            [
                UUID("5b016c9f-7146-465c-9907-d9f34575848a"),
                UUID("b49148b7-2169-4530-b42e-b62ce1153f4d"),
                UUID("00b3a155-662d-4537-aabb-552908c1cc99"),
                UUID("0aaf29bd-efc5-4d42-9827-1787c6a944b9")
            ]
            ),
            ("Casual and everyday wear for jeans, leggings, or trousers for men and women",
             [
                UUID("eec31101-7bf8-47a6-8607-4193cadbe13f"),
                UUID("6e7eacea-164d-4bbb-89ba-8366e92a8758"),
                UUID("cbcc5247-03c6-471a-8460-27699f5dc28e"),
                UUID("cc1cddcf-400b-412d-8d02-591de1a6f832"),
                UUID("0f87c2b1-67fa-423d-85a1-9ca0d618a8c3")
             ]

            )
        ]
        mrr_results = []
        precision_results = []
        recall_results = []
        for search_query, expected_uuids in eval_set:
            product_list = hybrid_product_search(session=create_session,
                                                search_query=search_query,
                                                model = EvalsProducts)
            
            k=len(product_list)

            recall = metrics.compute_recall(products=product_list,
                                            expected_ids=expected_uuids)
            recall_results.append(recall)
            
            precision = metrics.compute_precision(products=product_list,
                                            expected_ids=expected_uuids,
                                            k=k)
            precision_results.append(precision)
            
            mrr = metrics.compute_mrr(products=product_list,
                                    expected_ids=expected_uuids)
            mrr_results.append(mrr)


        print(f"""
        Recall:{round(mean(recall_results),2)}
        Precision:{round(mean(precision_results),2)}
        MRR:{round(mean(mrr_results), 2)}
        """)

        assert 0 < mean(recall_results) < 1
        assert 0 < mean(precision_results) < 1
        assert 0 < mean(mrr_results) < 1

class TestHybridSearchEndpoint:
    def test_baseline_metrics(self, client_test_ready, n=500):
        """
        test the execution time of the hybrid search endpoint if there are 0% cache hits

        Args:
            n: the number of times the loop will run
        """
        
        search_query = "leggings"

        execution_results = metrics.compute_execution_time_hybrid(client=client_test_ready,
                                                                search_query=search_query, 
                                                                n=n,
                                                                prefix=config.prefix_hybrid)

        avg_execution_time = median(execution_results)
        print(f"Average execution time of hybrid search funtino with 0 cache hits: {avg_execution_time}")

    def test_hybrid_cache_exec(self, client_test_ready, preprocessing_cache_fixture, n=500):
        """
        measures average execution duration when hybrid cache is hit

        Args:
            n: sample size
        """
        #create cache for hybrid
        search_query = "leggings"
        #execute hybrid search func
        clean_results = preprocessing_cache.preprocessing_create_cache(preprocessing_cache_fixture)
        create_cache(prefix= config.prefix_hybrid,
                     user_query= search_query,
                     value= clean_results,
                     ttl=config.ttl_cache)

        execution_results=metrics.compute_execution_time_hybrid(client=client_test_ready, 
                                                                search_query=search_query,
                                                                n=n, 
                                                                cache_use=True)
        
        avg_execution_time=median(execution_results)
        print(f"Average execution time when hybrid search cache is hit: {avg_execution_time}")
    
    #@pytest.mark.skip()
    def test_fallback_option_no_cache(self, client_test_ready, n=500):
        """
        test the execution time of the hybrid search endpoint if there are 0% cache hits

        Args:
            n: the number of times the loop will run
        """
        
        search_query = "some random bullshit"
        execution_results=metrics.compute_execution_time_hybrid(client=client_test_ready, 
                                                        search_query=search_query,
                                                        n=n, 
                                                        cache_use=False,
                                                        prefix=config.prefix_fallback)

        avg_execution_time = median(execution_results)
        print(f"Average execution time of hybrid search funtino with 0 cache hits: {avg_execution_time}")

    def test_fallback_option_cache(search_query, client_test_ready, 
                                   preprocessing_cache_fixture, n=500):
                
        #create cache for fallback
        search_query = "some random bullshit"
        #execute hybrid search func
        clean_results = preprocessing_cache.preprocessing_create_cache(preprocessing_cache_fixture)
        create_cache(prefix= config.prefix_fallback,
                     user_query= search_query,
                     value= clean_results,
                     ttl=config.ttl_cache)

        execution_results=metrics.compute_execution_time_hybrid(client=client_test_ready, 
                                                                search_query=search_query,
                                                                n=n, 
                                                                cache_use=True)
        
        avg_execution_time=median(execution_results)
        print(f"Average execution time when hybrid search cache is hit: {avg_execution_time}")

    def test_hybrid_cache_hit(self, client_test_ready, 
                              preprocessing_cache_fixture,
                              n=500):
        search_query = "leggings"

        #retrieve sample size for hybrid search no cache
        hybrid_no_cache_results = metrics.compute_execution_time_hybrid(client=client_test_ready,
                                                                search_query=search_query, 
                                                                n=n,
                                                                prefix=config.prefix_hybrid)


        #retrieve sample size for hybrid with cache
        clean_results = preprocessing_cache.preprocessing_create_cache(preprocessing_cache_fixture)
        create_cache(prefix= config.prefix_hybrid,
                     user_query= search_query,
                     value= clean_results,
                     ttl=config.ttl_cache)

        hybrid_cache_results=metrics.compute_execution_time_hybrid(client=client_test_ready, 
                                                                search_query=search_query,
                                                                n=n, 
                                                                cache_use=True)
        

        cache_hit_rate = [0.1, 0.2, 0.3, 0.4, 0.5]
        mean_exeuction_results = []
        for cache_hit in cache_hit_rate:
            cache_hybrid_get = math.floor(n*cache_hit)
            cache_no_hybrid = n - cache_hybrid_get

            execution_list_no_cache = random.choices(hybrid_no_cache_results, k=cache_no_hybrid)
            execution_list_with_cache = random.choices(hybrid_cache_results, k=cache_hybrid_get)

            results = median(execution_list_no_cache + execution_list_with_cache)
            mean_exeuction_results.append(results)

            print(f"Hybrid Cache Hit Rate: {cache_hit*100}%, Mean Execution Time: {results}")

    def test_fallback_cache_hit(self, client_test_ready, 
                            preprocessing_cache_fixture,
                            n=100):
        search_query = "some random bullshit no one needs to know"

        #retrieve sample size for hybrid search no cache
        fallback_no_cache_results = metrics.compute_execution_time_hybrid(client=client_test_ready,
                                                                search_query=search_query, 
                                                                n=n,
                                                                prefix=config.prefix_fallback)


        #retrieve sample size for fallback with cache
        clean_results = preprocessing_cache.preprocessing_create_cache(preprocessing_cache_fixture)
        create_cache(prefix= config.prefix_fallback,
                    user_query= search_query,
                    value= clean_results,
                    ttl=config.ttl_cache)

        fallback_cache_results=metrics.compute_execution_time_hybrid(client=client_test_ready, 
                                                                search_query=search_query,
                                                                n=n, 
                                                                cache_use=True)
        

        cache_hit_rate = [0.1, 0.15, 0.2, 0.25, 0.3]
        mean_exeuction_results = []
        print(f"Mean Execution time for fallback without cache hit: {median(fallback_no_cache_results )}")
        for cache_hit in cache_hit_rate:
            cache_fallback_get = math.floor(n*cache_hit)
            cache_no_fallback = n - cache_fallback_get

            execution_list_no_cache = random.choices(fallback_no_cache_results, k=cache_no_fallback)
            execution_list_with_cache = random.choices(fallback_cache_results, k=cache_fallback_get)

            results = median(execution_list_no_cache + execution_list_with_cache)
            mean_exeuction_results.append(results)

            print(f"Fallback Cache Hit Rate: {cache_hit*100}%, Mean Execution Time: {results}")