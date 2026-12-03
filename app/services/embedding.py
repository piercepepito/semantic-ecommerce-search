from app.core.config import EMBEDDING_MODEL

from sentence_transformers import SentenceTransformer

from app.core import exceptions

import logging
logger = logging.getLogger(__name__)

class EmbeddingService:
    def __init__(self):
        self.embed_model = SentenceTransformer(EMBEDDING_MODEL)

    def create_embedding(self, text: str) -> list[float]:
        """
        Strips off any excess and trailing whitespaces and creates a vector representation of a string of text
        Args:
            text: the input to be turned into an embedding
        Returns:
            list[float]: the embedded vector
        Raises:
            EmbeddingGenerationError: an error while creating an embedding
        """
        logging.info(f"Creating an embedding from {text}")

        try:
            if not text or len(text.strip()) == 0:
                        raise ValueError("Input text cannot be empty")
            
            text=text.strip()

            embedding = self.embed_model.encode(text)

            logging.info("Embedding succesfully created")
            return embedding

        except ValueError as e:
            logging.exception("Missing data input while creating an embedding")
            raise exceptions.EmbeddingGenerationError(
                "Invalid input for embedding model"
            ) from e
        
        except Exception as e:
            logging.exception("Error while creating an embedding")
            raise exceptions.EmbeddingGenerationError(
                "Failed to generate an embedding"
                ) from e