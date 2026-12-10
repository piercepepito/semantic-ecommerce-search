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
