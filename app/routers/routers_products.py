from fastapi import APIRouter, status, Depends, HTTPException, Request

from app.services import products_services
from app.database.db import get_db
from app.core import dependencies

from app.schemas import products

from sqlalchemy.orm import Session
from sqlalchemy.exc import DBAPIError, NoResultFound

from uuid import UUID

router = APIRouter(
    prefix="/products",
    tags=["Products"]
)

@router.post("/",
             status_code=status.HTTP_201_CREATED,
             response_model=products.ProductResponse)
def create_product_endpoint(
    product_create: products.ProductCreate,
    session: Session = Depends(get_db)):
    """
    Creates a new product into the database
    """
    try:
        return products_services.create_product(session=session,
                                                product_create=product_create)
    
    except DBAPIError as e:
        raise HTTPException(
            status_code = status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail = "database error occured while creating new product into table"
        )

@router.patch("/{product_id}",
              status_code=status.HTTP_200_OK,
              response_model=products.ProductResponse)
def update_product_endpoint(product_id:UUID,
                            product_update: products.ProductUpdate,
                            session = Depends(get_db),
                            embedding_service = Depends(dependencies.get_embedding_service)):
    """
    Updates all fields that have been filled up by the user
    """
    try:
        updated_product = products_services.update_product(session=session, embedding_service=embedding_service,
                                                           product_id=product_id, product_update=product_update)

        return updated_product
    except NoResultFound as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Unable to find product. Please check product_id"
        )
    except DBAPIError as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="database error occured, while updating product metadata"
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An unexpected error occured while trying to update product"
        )