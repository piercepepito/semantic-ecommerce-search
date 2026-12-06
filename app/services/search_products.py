from sqlalchemy import Select
from sqlalchemy.orm import Session
from sqlalchemy.exc import DBAPIError

from app.core import exceptions

from app.database.models import Products

from app.services import embedding

import logging
logger = logging.getLogger(__name__)


def semantic_search_product(search_query: str,
                   session:Session,
                   model = Products, 
                   limit: int = 10,
                   threshold: float = 0.5,
                   embedding_services: embedding.EmbeddingService = embedding.EmbeddingService()) -> list[Products]:
    """
    Searches for products inside the database using semantic search.
    When no products are to be seen, a fallback option is used where it search for the 
    newly added products inside the database.

    Args:
        search_query: the query of the user
        limit: the number of items that will be returned by sqlalchemy
        threshold: the minimum cosine distance before cut off
        embedding_services: the embedding class function
    Returns:
        list[Products]: a list of all returned results from the search query
    Raises:
        DBAPIError: a database error 
    """
    try:
        logger.info(f"Retrieving results from search query: {search_query}")
        #convert each query into an embedding
        search_embedding = embedding_services.create_embedding(text=search_query)
        distance = model.embedding.cosine_distance(search_embedding)

        stmt = (
                Select(model)
                .where(distance <= threshold,
                       model.is_active == True)
                .order_by(distance)
                .limit(limit=limit)
                )
        
        results = session.execute(statement=stmt).scalars().all()
        logger.info("Succesfully found results from search query")
        
        return results
    
    except DBAPIError as e:
        logger.exception("Database error occured while searching query from database")
        raise exceptions.DatabaseStorageError("A database error occured while searching products in the database. Try again later.")
    except Exception as e:
        logger.exception("An unexpected error occured")
        raise exceptions.DatabaseStorageError("An unexpected error occured while searching for similar products.")

def fallback_product_search(
        session: Session,
        limit: int = 10) -> list[Products]:
    try:
        logging.info("Retrieving fallback product options")
        stmt = (Select(Products)
                .where(Products.is_active == True)
                .order_by(Products.created_at.desc())
                .limit(limit=limit))

        results = session.execute(stmt).scalars().all()
        logging.info("Succesfully retrieved fallback product options")
        return results

    except DBAPIError:
        logging.exception("Database error occured while searching query from database")
        raise exceptions.DatabaseStorageError("Database error occured while searching fallback options")
    except Exception:
        logging.exception("An unexpected error occured")
        raise exceptions.DatabaseStorageError("An unexpected error occured while retrieving fallback options")
