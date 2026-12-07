from app.services import products_services, embedding

from sqlalchemy.exc import DBAPIError, NoResultFound
from app.core import exceptions

import pytest
from unittest.mock import Mock, patch

from app.schemas.products import ProductUpdate
from app.database.models import Products

from uuid import uuid4

class TestCreateProduct:
    @patch("app.services.products_services.Session")
    def test_db_api_error(self, mock_session, 
                          valid_input_product_create):

        mock_session.add.side_effect = DBAPIError(
            "Simulated db error",
            params=None,
            orig=None
        )
        with pytest.raises(exceptions.DatabaseStorageError,
                           match="Failed to create a product in the database") as e:
            products_services.create_product(session=mock_session,
                                    product_create=valid_input_product_create)


    @patch("app.services.products_services.Session")
    def test_general_error(self, mock_session, valid_input_product_create):

        mock_session.add.side_effect = Exception()

        with pytest.raises(exceptions.DatabaseStorageError,
                           match="Unexpected error occured while creating a product in the database") as e:
            products_services.create_product(session=mock_session,
                                    product_create=valid_input_product_create)

class TestUpdateProduct:
    @patch("app.services.products_services.Session")
    def test_noresult_found(self, mock_session):

        mock_session.execute.return_value.scalar_one.side_effect = NoResultFound

        mock_uuid = uuid4()
        mock_product_update = ProductUpdate.model_validate({"name":"some random name"})

        with pytest.raises(exceptions.DatabaseStorageError,
                           match="Unable to find the result. Please check the product_id") as e:
            products_services.update_product(session = mock_session,
                                             product_id=mock_uuid,
                                             product_update=mock_product_update,
                                             embedding_service=embedding.EmbeddingService())
    
    @patch("app.services.products_services.Session")
    def test_dbapi_error(self, mock_session, valid_input_product_create):
        mock_existing_product = Products(
            name="Nike Jordans",
            brand="Nike",
            description="Tennis Shoes",
            category="Shoes",
            attributes={"color":"white", "size":10},
            price=6000
        )
        
        mock_session.execute.return_value.scalar_one.return_value = mock_existing_product

        mock_session.commit.side_effect = DBAPIError(
            "trouble commiting updated data into database",
            params=None,
            orig=None
        )

        mock_uuid = uuid4()

        with pytest.raises(exceptions.DatabaseStorageError,
                           match="An unexpected database erroro occured while updating the product data") as e:
            products_services.update_product(session = mock_session,
                                            product_id=mock_uuid,
                                            product_update=valid_input_product_create,
                                            embedding_service=embedding.EmbeddingService())

        mock_session.rollback.assert_called_once()

    @patch("app.services.products_services.Session")
    def test_general_error(self, mock_session, valid_input_product_create):
        mock_existing_product = Products(
            name="Nike Jordans",
            brand="Nike",
            description="Tennis Shoes",
            category="Shoes",
            attributes={"color":"white", "size":10},
            price=6_000
        )
        
        mock_session.execute.return_value.scalar_one.return_value = mock_existing_product

        mock_session.commit.side_effect = Exception()

        mock_uuid = uuid4()

        with pytest.raises(exceptions.DatabaseStorageError,
                           match="An unexpected error occured while updateing the product metadata") as e:
            products_services.update_product(session = mock_session,
                                            product_id=mock_uuid,
                                            product_update=valid_input_product_create,
                                            embedding_service=embedding.EmbeddingService())

        mock_session.rollback.assert_called_once()