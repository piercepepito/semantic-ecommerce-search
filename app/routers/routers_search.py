from fastapi import APIRouter, status, HTTPException, Depends
from app.database.db import get_db
from app.database.models import EvalsProducts

from app.services.search_products import hybrid_product_search, fallback_product_search

from app.core import exceptions, dependencies

from app.schemas import products

from app.cache import cache_service
from app.utils import preprocessing_cache

from app import config

import logging
logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/search",
    tags=["Search"]
)

@router.post("/",
             status_code=status.HTTP_200_OK,
             response_model=products.ProductSearchResponse)
def hybrid_search_endpoint(
        search_query: products.ProductSearch, 
        model= EvalsProducts,
        embedding_services = Depends(dependencies.get_embedding_service),
        session=Depends(get_db)
        ):
    """
    Does a hybrid search from the user query. When there are no results found from doing hybrid search, a fallback search will be done.

    Args:
        search_query: the user's search query
        model: the ORM model being used
        embedding_services: the mebedding class being used to convert the user query into a vector
        session: an ORM session
    Returns:
        list[dict]: a list of products as a result of the hybrid/fallback search
    """
    try:
        logging.info("Searching products using hybrid search")
        search_result = hybrid_product_search(session=session,
                                            search_query=search_query.product_search_query,
                                            embedding_services=embedding_services,
                                            model=model)

        if len(search_result) == 0:
            logging.info("Unable to find search results. Using fallback product search.")
            search_result = fallback_product_search(session=session, 
                                                    user_query=search_query.product_search_query)   

        logging.info("Succesfully found products")
        return {"product_search":search_result}
    
    except exceptions.DatabaseStorageError as e:
        logging.exception("An unexpected error occured while retrieving products")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An unexpected error occured") from e