from sqlalchemy import Select, func
from sqlalchemy.orm import Session, DeclarativeBase
from sqlalchemy.exc import DBAPIError, SQLAlchemyError

from app.core import exceptions

from app.database.models import Products

from app.services import embedding
from app.cache import cache_service

from app import config

from app.utils import preprocessing_cache

import logging
logger = logging.getLogger(__name__)


def _sum_nums(*args) -> float:
    """
    computes the sum of all arguments. This a helper function which will be used for hybrid search func
    """
    return sum(args)

def _compute_RRF(rank, k: int = 60) -> float:
    """
    computes the reciprocal rank fusion. This only computes for a single result. If the product si shown on both lists, then a separate 
    call function should be done.

    Args:
        k: a constant being used to minimize the bias for high positioned items
        rank: the position of the product
    Returns:
        float: the RRF score of the product
    """
    return (1/(k+rank))

def exact_keyword_search(session: Session, 
                         search_query: str,
                         model: type[DeclarativeBase], 
                         k: int = 10) -> list:
    """
    uses an exact keyword search to find the products based on the query

    Args:
        session: a SQLAlchemt ORM session, used to connect to the db
        search_query: user's search query
        model: type of ORM model being used
        k: total amount of items returned from the sql query
    Returns:
        list: a list of ORM Model objects
    """
    try:
        logging.info(f"Retrieving dataset using exact keyword search: {search_query}")
        query_vector = func.websearch_to_tsquery("english", search_query)

        stmt = (
            Select(model)
            .where(model.search_vector.op("@@")(query_vector))
            .order_by(func.ts_rank(model.search_vector, query_vector).desc())
            .limit(limit=k)
        )

        products_returned = session.execute(stmt).scalars().all()
        logging.info("Succesfuilly retrieved data from exact keyword search method")

        return products_returned
    
    except DBAPIError as e:
        logging.exception("A database error occured while trying to search for products")
        raise exceptions.DatabaseStorageError("database error occured while trying to find the product. Please try again later.") from e
    except SQLAlchemyError as e:
        logging.exception("SQL Alchemy search failed")
        raise exceptions.DatabaseStorageError("SQL Alchemy error occured") from e
    except Exception as e:
        logging.exception("An unexpected error occured while trying to search for products")
        raise exceptions.DatabaseStorageError("An unexpected error occured while trying to search for products.") from e
    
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
        raise exceptions.DatabaseStorageError("A database error occured while searching products in the database. Try again later.") from e
    except SQLAlchemyError as e:
        logging.exception("SQL Alchemy search failed")
        raise exceptions.DatabaseStorageError("SQL Alchemy error occured") from e
    except Exception as e:
        logger.exception("An unexpected error occured")
        raise exceptions.DatabaseStorageError("An unexpected error occured while searching for similar products.") from e

def fallback_product_search(
        session: Session,
        user_query: str = config.fallback_search_query,
        limit: int = config.total_results,
        model: type[DeclarativeBase] = Products) -> list[Products]:
    """
    A fallback search whenever hybrid search returns nothing. It takes the top k most recent added products into the db.

    Args:
        user_query: the user's product search query
        session: an ORM session
        limit: the total number of products returned
        model: the ORM object being used in the db. Mainly used for testing or development purpose
    Returns:
        list: a list of either Products or EvalsTest objects
    """
    fallback_search_query = config.fallback_search_query
    try:
        logging.info("Retrieving fallback product options through db")
        cache_results = cache_service.retrieve_cache(prefix=config.prefix_fallback, 
                                                     user_query=user_query)
        results = preprocessing_cache.preprocessing_retrieve_cache(cache_results=cache_results)

        if results is None:
            logging.info("Retrieving fallback product options through db")
            stmt = (Select(model)
                    .where(model.is_active == True)
                    .order_by(model.created_at.desc())
                    .limit(limit=limit))

            results = session.execute(stmt).scalars().all()

        logging.info("Creating cache for fallback results")
        preprocess_results = preprocessing_cache.preprocessing_create_cache(search_results=results)
        #fallback_search_query=config.fallback_search_query
        cache_service.create_cache(prefix=config.prefix_fallback, 
                                   user_query=user_query,
                                   value=preprocess_results,
                                   ttl=config.ttl_cache)
        logging.info("Succesfully retrieved fallback product options")
        return results

    except DBAPIError as e:
        logging.exception("Database error occured while searching query from database")
        raise exceptions.DatabaseStorageError("Database error occured while searching fallback options") from e
    except SQLAlchemyError as e:
        logging.exception("SQL Alchemy search failed")
        raise exceptions.DatabaseStorageError("SQL Alchemy error occured") from e
    except Exception as e:
        logging.exception("An unexpected error occured")
        raise exceptions.DatabaseStorageError("An unexpected error occured while retrieving fallback options") from e

def hybrid_product_search(session: Session,
                          search_query: str,
                          embedding_services: embedding.EmbeddingService = embedding.EmbeddingService(),
                          model = Products) -> list:
    """
    Combines the results of semantic and exact keyword search algorithms and reranks the product order

    Args:
        session: an ORM session
        search_query: the user's search query
        model: the ORM object being used
    Returns:
        list: a list of ORM objects
    """
    try:
        logging.info("Retrieving cache from hybrid search result")
        cache_results = cache_service.retrieve_cache(prefix=config.prefix_hybrid, 
                                                    user_query=search_query)
        ranked_results = preprocessing_cache.preprocessing_retrieve_cache(
                                                    cache_results=cache_results)

        if ranked_results is None:
            semantic_results = semantic_search_product(session=session,
                                                    search_query=search_query,
                                                    embedding_services=embedding_services,
                                                    model=model)
            exact_keyword_results = exact_keyword_search(session=session,
                                                        search_query=search_query,
                                                        model=model)

            search_list_append = list(enumerate(exact_keyword_results)) + list(enumerate(semantic_results))

            uuids = set([uuid.id for position, uuid in search_list_append])

            product_position_score={}
            for uuid_index, uuid in enumerate(uuids):
                indices = [position+1 for position, value_append in search_list_append if value_append.id == uuid]

                rrf_initial = [_compute_RRF(rank = position) for position in indices]
                rrf = _sum_nums(*rrf_initial)

                product_position_score[uuid] = rrf

            sorted_scores = sorted(product_position_score.items(), key=lambda item: item[1], reverse=True)

            results = {
                product.id: product
                for product in exact_keyword_results + semantic_results
            }

            ranked_results = [
                results[rrf_results[0]] for index, rrf_results in enumerate(sorted_scores)
            ]
            logging.info("Succesfully searched products using hybrid search")

        if len(ranked_results) > 0:
            logging.info("Creating cache for hybrid searched result")
            preprocess_results = preprocessing_cache.preprocessing_create_cache(search_results=ranked_results)
            cache_service.create_cache(prefix=config.prefix_hybrid, 
                                        user_query=search_query,
                                        value=preprocess_results,
                                        ttl=config.ttl_cache)

        return ranked_results
    
    except exceptions.DatabaseStorageError as e:
        raise