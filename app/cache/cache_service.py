import redis
from app.cache import redis_client

from typing import Any

import json

import logging
logger = logging.getLogger(__name__)

def create_cache(prefix: str,
                 cache_key: str,
                 value: Any,
                 ttl: int) -> bool:
    """
    Creates a cache top be stored into redis

    Args:
        prefix: a way of reprensenting the type of cached key
        cache_key: the hashed string key
        value: the output of the products using get endpoint
        ttl: time to live
    Returns:
        bool: returns True if cache has been properly stored into Redis
    """
    try:
        logging.info(f"Creating cache key for {prefix}")

        cached_key = f"{prefix}:{cache_key}"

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
                cache_key: str) -> list|None:
    """
    Retrieving cached data from redis

    Args:
        prefix: a way of reprensenting the type of cached key
        cache_key: the hashed string key
    Return
        list|None: the returned listed products
    """
    try:
        logging.info("Retrieving cached value")
        cached_key = f"{prefix}:{cache_key}"

        cached_value = redis_client.redis_cache.get(cached_key)

        logging.info("Succesfully retrieved cached value")

        return json.loads(cached_value)
    
    except redis.exceptions.RedisError as e:
        logging.exception("An error occured while trying to retrieve cached data")
        return None