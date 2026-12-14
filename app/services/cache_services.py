
import hashlib

def create_hash(user_query: str) -> str:
    """
    Creates a hash key which would be used for the caching

    Args:
        user_query: the user queryt used when asking for a product
    Returns:
        str: a hexadecimal of the string  with 64 length
    """
    clean_user_query = user_query.strip().lower().encode("utf-8")

    return hashlib.sha256(data=clean_user_query).hexdigest()