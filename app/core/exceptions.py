class EmbeddingGenerationError(Exception):
    "raises when an error occured while creating an embedding"
    pass

class DatabaseStorageError(Exception):
    "raises when an error occured while doing an operation with the database"
    pass