from app.database.models import EvalsProducts

import time

from app import config
from app.cache.redis_client import redis_cache
from app.services import cache_services

def compute_recall(products: list[EvalsProducts], 
                   expected_ids: list) -> float:
    """
    Computes for the number of items that have been retrieveed compared to the actual
    
    Args:
        products: a list of ORM objects that is the output of the semantic search product func
        expected_ids: the expected ids that should show up
    Returns:
        float: the recall metric
    """
    try:
        captured_products = [product for product in products if product.id in expected_ids]

        recall = len(captured_products)/len(expected_ids)
        return round(recall, 2)
    
    except ZeroDivisionError:
        raise

def compute_precision(products: list[EvalsProducts], 
                      expected_ids: list, 
                      k: int =10) -> float:
    """
    Computes for the precision of the search engine. Of the products that have been returned,
    how many of it are the ones you expect.

    Args:
        products: a list of ORM objects that is the output of the semantic search product func
        expected_ids: the expected ids that should show up
        k: the number of output items for the products list
    Returns:
        float: the precision metric
    """
    try:
        captured_products = [product for product in products if product.id in expected_ids]
        
        precision = len(captured_products)/k
        return round(precision, 2)
    
    except ZeroDivisionError:
        raise

def compute_mrr(products: list[EvalsProducts], 
                expected_ids: list) -> float:
    """
    Computes for the Mean Reciprocal Rank. Measures how near the retrieved results are at the top.
    Args:
        products: a list of ORM objects that is the output of the semantic search product func
        expected_ids: the expected ids that should show up
    Returns:
        float: the average mrr
    """
    try:
        mrr_list = []
        num=1
        for product in products:
            if product.id in expected_ids:
                rr_compute = 1/num
            else:
                rr_compute = 0

            num += 1
            mrr_list.append(rr_compute)

        mrr = sum(mrr_list)/len(expected_ids)
        return round(mrr, 2)
    
    except ZeroDivisionError:
        raise()

def compute_execution_time_hybrid(client, 
                                  search_query: str,
                                  n:float = 100,
                                  cache_use=False,
                                  prefix: str = None) -> list:
    """
    Computes for how long the hybrid search function executes

    Args:
        client: client
        searhc_query: the query of the user
        n: sample size
    Returns:
        list: a list of all time recorded, which has a len of n
    """
    execution_results = []
    for x in range(n):
        start=time.perf_counter()
        _ = client.post("/search/", json={"product_search_query":search_query})
        end=time.perf_counter()

        #record the execution time
        execution_time = end-start
        execution_results.append(execution_time)

        if cache_use==False:
            #delete the key
            if prefix == config.prefix_fallback:
                search_query = config.fallback_search_query

            cache_key = prefix + ":" + cache_services.create_hash(user_query=search_query)
            delete_result = redis_cache.delete(cache_key)

            if delete_result == 0:
                raise Exception("Unable to delete redis cache key")
        
    return execution_results