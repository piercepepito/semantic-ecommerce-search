from app.services import products_services
from app.services import embedding

import pytest

from app.schemas import products

@pytest.mark.integration
class TestIntProductCreate:
    def test_valid_input(self, valid_input_product_create, create_session):
        new_product = products_services.create_product(session = create_session,
                                              product_create=valid_input_product_create)

        print(new_product)
        assert new_product.id is not None
        assert new_product.created_at is not None
        assert isinstance(new_product.embedding, list)
        assert new_product.name == valid_input_product_create.name
        assert new_product.brand == valid_input_product_create.brand
        assert new_product.description == valid_input_product_create.description
        assert new_product.category == valid_input_product_create.category
        assert new_product.attributes == valid_input_product_create.attributes
        assert new_product.price == valid_input_product_create.price

@pytest.mark.integration
class TestIntProductUpdate:
    def test_valid_input(self, create_session, valid_input_product_create):
        new_product=products_services.create_product(session = create_session,
                                              product_create=valid_input_product_create)

        product_update_input=products.ProductUpdate(
            name = "New Name"
        )

        updated_product = products_services.update_product(
            session=create_session, 
            product_id=new_product.id,
            product_update=product_update_input,
            embedding_service = embedding.EmbeddingService()
        )

        assert updated_product.id == new_product.id
        assert updated_product.name == product_update_input.name
        assert updated_product.description == valid_input_product_create.description

        