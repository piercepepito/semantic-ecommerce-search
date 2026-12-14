import redis
from app.cache import redis_client

from typing import Any

import json

from app.services import cache_services

import logging
logger = logging.getLogger(__name__)

def create_cache(prefix: str,
                 user_query: str,
                 value: Any,
                 ttl: int) -> bool:
    """
    Creates a cache top be stored into redis

    Args:
        prefix: a way of reprensenting the type of cached key
        user_query: the user_query
        value: the output of the products using get endpoint
        ttl: time to live
    Returns:
        bool: returns True if cache has been properly stored into Redis
    """
    try:
        logging.info(f"Creating cache key for {prefix}")

        hash_key = cache_services.create_hash(user_query)

        cached_key = f"{prefix}:{hash_key}"

        redis_client.redis_cache.set(
            name= cached_key,
            value=json.dumps(value),
            ex=ttl
        )

        logging.info("Succesfully created cache key")

        return True
    
    except redis.exceptions.RedisError as e:
        logging.exception("Unable to save cache into Redis")
        return False

def retrieve_cache(prefix: str,
                user_query: str) -> list|None:
    """
    Retrieving cached data from redis

    Args:
        prefix: a way of reprensenting the type of cached key
        user_query: the hashed string key
    Return
        list|None: the returned listed products
    """
    try:
        logging.info("Retrieving cached value")
        hash_key = cache_services.create_hash(user_query=user_query)
        cached_key = f"{prefix}:{hash_key}"

        cached_value = redis_client.redis_cache.get(cached_key)

        logging.info("Succesfully retrieved cached value")

        if cached_value is None:
            return None
        else:
            return json.loads(cached_value)
    
    except redis.exceptions.RedisError as e:
        logging.exception("An error occured while trying to retrieve cached data")
        return None