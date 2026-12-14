import pytest

from app.schemas import products

from app.database.db import get_db
from app.database.models import EvalsProducts

from fastapi.testclient import TestClient
from app.main import e_comm_app

from app.database import models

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

@pytest.fixture
def preprocessing_cache_fixture():
    """
    An evaluation sample set to check if the preprocessing would work for 
    the api endpoint
    """
    return  [
            models.Products(id="550e8400-e29b-41d4-a716-446655440000", 
                            name="ertiojngjkl",
                            brand="adsfjbkdfsjhbk", 
                            description="fgdbsfhijndjk",
                            category="dfgsbjnkdfjnsk",
                            attributes={
                                "color":"dsjkdfsjnk"
                            },
                            price=30000,
                            is_active=True,
                            created_at="2026-10-29 21:28:39+00:00",
                            update_at="2026-10-29 21:28:39+00:00"
                            ),
            models.Products(id="7c9e6679-7425-40de-944b-e07fc1f90ae7", 
                            name="ertdfsgnbgjkl",
                            brand="adsfjbkdfsjhbk", 
                            description="fgdbsfbhjjndjk",
                            category="dfgsbjnkdfjnsk",
                            attributes={
                                "color":"dsjkdfsjnk"
                            },
                            price=12000,
                            is_active=True,
                            created_at="2026-10-29 21:28:39+00:00",
                            update_at="2026-10-29 21:28:39+00:00"
                            )
            ]

@pytest.fixture
def preprocessing_create_cache_expected_result():
    return [
            {'name': 'ertiojngjkl', 'brand': 'adsfjbkdfsjhbk', 
             'description': 'fgdbsfhijndjk', 'category': 'dfgsbjnkdfjnsk', 
             'attributes': 
                {'color': 'dsjkdfsjnk'}, 
            'price': 30000.0, 
            'id': '550e8400-e29b-41d4-a716-446655440000', 
            'is_active': True, 
            'created_at': '2026-10-29T21:28:39Z'}, 
            {'name': 'ertdfsgnbgjkl', 'brand': 'adsfjbkdfsjhbk', 
             'description': 'fgdbsfbhjjndjk', 'category': 'dfgsbjnkdfjnsk', 
             'attributes': {'color': 'dsjkdfsjnk'}, 
             'price': 12000.0, 
             'id': '7c9e6679-7425-40de-944b-e07fc1f90ae7', 
             'is_active': True, 
             'created_at': '2026-10-29T21:28:39Z'}
             ]
    

@pytest.fixture
def eval_set_metrics():
    """
    an evaluation dataset used to check if the eval metrics function are working as expected
    """

    return [
        EvalsProducts(id="aaa"),
        EvalsProducts(id="bbb"),
        EvalsProducts(id="ccc"),
        EvalsProducts(id="ddd"),
        EvalsProducts(id="eee"),
        EvalsProducts(id="fff"),
        EvalsProducts(id="ggg"),
        EvalsProducts(id="hhh"),
        EvalsProducts(id="iii"),
        EvalsProducts(id="jjj"),
    ]