from app.schemas import products

def preprocessing_create_cache(search_results) -> list[dict]:
    """
    Converts the output of the searches which is a list of ORM objects, into
    a list of dictionaries

    Args:
        search_results: the output of the hybrid/fallback search.
    Returns:
        list[dict]: a preprocessed list of dictionaries that would used
        as input for creating a cache
    """
    validated_products = [
        products.ProductResponse.model_validate(product)
        for product in search_results
                      ]

    cache_input_product = [
        product.model_dump(mode="json")
        for product in validated_products
    ]

    return cache_input_product

def preprocessing_retrieve_cache(cache_results: list[dict]) -> list[products.ProductResponse]:
    """
    Preprocess the retrieved cache results to be validated by FastAPI and used as the returned value in the endpoint

    Args:
        cache_result: the result of the func retrieve_cache
    Returns:
        list[products.ProductResponse]: 
    """
    if cache_results is None:
        return None
    else:
        return [
                products.ProductResponse.model_validate(product) 
                for product in cache_results
                ]
