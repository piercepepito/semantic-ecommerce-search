import pytest

from app.schemas import products

from app.database.db import get_db

from fastapi.testclient import TestClient
from app.main import e_comm_app

@pytest.fixture
def create_session():
    db = next(get_db())

    try:
        yield db
    except:
        db.rollback()
        db.close()

@pytest.fixture
def client_test_ready():
    with TestClient(app=e_comm_app) as client:
        yield client


@pytest.fixture()
def valid_input_product_create():
    """
    dummy data used for testing Product Create
    """
    input = {
    "name":"sample name",
    "brand":"sample brand",
    "description": "sample description",
    "category":"apparrel",
    "attributes":{
        "size":"medium",
        "color":"blue green"
    },
    "price":589.99
    }


    return products.ProductCreate.model_validate(input)