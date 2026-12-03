from sqlalchemy.orm import Session
from app.schemas import products

from app.database import models

from app.services import embedding, product_preprocessing

from sqlalchemy import select
from sqlalchemy.exc import DBAPIError, NoResultFound
from app.core import exceptions

from app.schemas import products
from uuid import UUID

from app.database import models

import logging
logger=logging.getLogger(__name__)

def create_product(session: Session, 
                   product_create: products.ProductCreate,
                   embedding_service: embedding.EmbeddingService = embedding.EmbeddingService()):
    """
    Creates a new product row into the products database

    Args:
        session: a SQLAlchemy ORM Session
        product_create: a pydantic object, that validated the input
    """
    try:
        logger.info("Creating a new product into database")

        product_description = product_preprocessing.preprocess_product_input(product_create)
        product_embedding = embedding_service.create_embedding(text=product_description)

        product_input = product_create.model_dump()
        product_input["embedding"] = product_embedding

        new_product = models.Products(**product_input)

        session.add(new_product)
        session.commit()
        session.refresh(new_product)

        logger.info("Successfully created new product into database")

        return new_product
    
    except DBAPIError as e:
        session.rollback()
        logger.exception("A database error occured while creating new product into database")
        raise exceptions.DatabaseStorageError("Failed to create a product in the database") from e

    except Exception as e:
        session.rollback()
        logger.exception("An unexpected error occurred while creating product into database")
        raise exceptions.DatabaseStorageError("Unexpected error occured while creating a product in the database") from e


def update_product(session: Session, 
                   product_id: UUID, 
                   product_update: products.ProductUpdate,
                   embedding_service: embedding.EmbeddingService = embedding.EmbeddingService()):
    """
    Updates all the fields that have been changed by the user and changes the embedding vector.

    Args:
        session: a SQLAlchemy ORM session
        product_id: the id of the product that should be updated
        product_update: the input parameters that have been edited by the user
        embedding_service: the embedding function needed for the product embedding to be updated
    Returns:
        The updated product description metadata
    Raises:
        DBAPIError: for database realted failures
        NoResultFoundError: did not find any results while searching for product
        Exception: general catch exception for any unexpected errors
    """
    try:
        logging.info(f"Updating product from product_id: {product_id}")

        stmt = select(models.Products).where(
            models.Products.id == product_id
        )
        existing_product = session.execute(stmt).scalar_one()

        #change all affected metadata
        for key, value in product_update.model_dump(exclude_unset=True).items():
            setattr(existing_product, key, value)

        product_embedding = products.ProductEmbedding.model_validate(existing_product)
        product_description = product_preprocessing.preprocess_product_input(product_embedding)
        existing_product.embedding = embedding_service.create_embedding(text=product_description)

        session.commit()
        session.refresh(existing_product)

        logging.info("Succesfully updated product metadata")
        return existing_product
    
    except NoResultFound as e:
        logging.exception("No result was found while searching for the product.")
        raise exceptions.DatabaseStorageError("Unable to find the result. Please check the product_id") from e

    except DBAPIError as e:
        session.rollback()
        logging.exception("An unexpected database erroro occured while updating the product data")
        raise exceptions.DatabaseStorageError("An unexpected database erroro occured while updating the product data") from e

    except Exception as e:
        session.rollback()
        logging.exception("An unexpected error occured while updating the product metadata")
        raise exceptions.DatabaseStorageError("An unexpected error occured while updateing the product metadata") from e
