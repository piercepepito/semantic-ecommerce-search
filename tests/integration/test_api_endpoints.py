import pytest

from fastapi.testclient import TestClient

from app.main import e_comm_app

client = TestClient(e_comm_app)

@pytest.mark.integration
class TestCreateProductEndpoint:
    def test_valid_input(self, valid_input_product_create, client_test_ready):
        response = client_test_ready.post("/products/", 
                                          json=valid_input_product_create.model_dump())

        assert response.status_code == 201

        data = response.json()

        assert data["id"] is not None
        assert data["created_at"] is not None
        assert "embedding" not in data
        assert data["name"] == valid_input_product_create.name
        assert data["description"] == valid_input_product_create.description
        assert data["price"] == valid_input_product_create.price
        assert data["is_active"] == True

@pytest.mark.integration
class TestUpdateProductEndpoint:
    def test_valid_input(self, valid_input_product_create, client_test_ready):

        new_product=client_test_ready.post("/products/", json=valid_input_product_create.model_dump())
        new_product_data=new_product.json()

        existing_product_id=new_product_data["id"]
        json_input={"name":"this is the new name", "price":30_000}
        updated_product=client_test_ready.patch(f"/products/{existing_product_id}",
                                     json=json_input)
        updated_product_data = updated_product.json()

        print(updated_product_data)

        assert updated_product.status_code == 200
        assert updated_product_data["id"] == existing_product_id
        assert updated_product_data["name"]== json_input["name"]
        assert updated_product_data["price"] == json_input["price"]

@pytest.mark.integration
class TestHybridSearchEndpoint:
    def test_valid_input(self, client_test_ready):
        response = client_test_ready.post("/search/",
                               json={"product_search_query":"leggings"})
    

        assert response.status_code == 200

        data_result = response.json()

        assert len(data_result["product_search"]) > 0

        for product in data_result["product_search"]:
            assert product["name"] is not None
            assert product["description"] is not None
            assert product["brand"] is not None
            assert product["category"] is not None
            assert product["id"] is not None
            assert product["price"] > 0

            assert "embedding" not in product
            assert "search_vector" not in product
