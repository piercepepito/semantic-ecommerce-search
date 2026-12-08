from pydantic import BaseModel, Field, ConfigDict

from datetime import datetime
from typing import Any, Optional
from uuid import UUID

class ProductCreate(BaseModel):
    name: str = Field(min_length=1)
    brand: str = Field(min_length=1)
    description: str = Field(min_length=1)
    category: str = Field(min_length=1)
    attributes: dict[str, Any]
    price: float = Field(gt=0)

class ProductResponse(ProductCreate):
    id: UUID
    is_active: bool
    created_at: datetime

    model_config=ConfigDict(from_attributes=True)

class ProductEmbedding(ProductCreate):
    model_config=ConfigDict(from_attributes=True)

class ProductUpdate(BaseModel):
    name: str | None = None 
    brand: str = None
    description: str = None
    category: str = None
    attributes: dict[str, Any] | None = None
    price: float | None = None

class ProductSearch(BaseModel):
    product_search_query: str = Field(max_length=50)

class ProductSearchResponse(BaseModel):
    product_search: list[ProductResponse]