from app.database.db import Base

from sqlalchemy import String, Text, DateTime, Uuid, ForeignKey, Boolean, Float, Computed
from sqlalchemy.dialects.postgresql import JSONB, TSVECTOR
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.sql import text

from pgvector.sqlalchemy import Vector

from typing import Any

from uuid import UUID
from datetime import datetime


class Products(Base):
    __tablename__="products"

    id:Mapped[UUID] = mapped_column(
                        Uuid,
                        primary_key=True,
                        server_default=text("gen_random_uuid()"))
    name: Mapped[str] = mapped_column(
                        String,
                        nullable=False)
    brand: Mapped[str] = mapped_column(
                        String,
                        nullable=False)
    description: Mapped[str] = mapped_column(
                        Text) 
    category: Mapped[str] = mapped_column(
                        String,
                        nullable=False)
    attributes: Mapped[dict[str, Any]] = mapped_column(
                        JSONB,
                        nullable=True)
    price: Mapped[float] = mapped_column(
                        Float,
                        nullable=False)
    is_active:Mapped[bool] = mapped_column(
                        Boolean,
                        nullable=False,
                        server_default=text("True"))
    embedding: Mapped[list[float]] = mapped_column(
                        Vector(384),
                        nullable=False)
    search_vector: Mapped[str] = mapped_column(
                        TSVECTOR,
                        Computed(
                            """
                            to_tsvector(
                                'english'::regconfig,
                                COALESCE(name, '') || ' ' ||
                                COALESCE(description, '') || ' ' ||
                                COALESCE(brand, '') || ' ' ||
                                COALESCE(category, '')
                            )
                            """,
                            persisted=True))
    update_at: Mapped[datetime] = mapped_column(
                        DateTime(timezone=True),
                        server_default=text("now()"))
    created_at:Mapped[datetime] = mapped_column(
                        DateTime(timezone=True),
                        server_default=text("now()"))

class Inventory(Base):
    __tablename__="inventory"

    id: Mapped[UUID] = mapped_column(
                        Uuid,
                        primary_key=True,
                        server_default=text("gen_random_uuid()"))
    product_id: Mapped[UUID] = mapped_column(
                        Uuid,
                        ForeignKey("products.id"),
                        nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
                        DateTime(timezone=True),
                        server_default=text("now()"))
    created_at: Mapped[datetime] = mapped_column(
                        DateTime(timezone=True),
                        server_default=text("now()"))

class EvalsProducts(Base):
    __tablename__="eval_products"

    id:Mapped[UUID] = mapped_column(
                        Uuid,
                        primary_key=True,
                        server_default=text("gen_random_uuid()"))
    name: Mapped[str] = mapped_column(
                        String,
                        nullable=False)
    brand: Mapped[str] = mapped_column(
                        String,
                        nullable=False)
    description: Mapped[str] = mapped_column(
                        Text) 
    category: Mapped[str] = mapped_column(
                        String,
                        nullable=False)
    attributes: Mapped[dict[str, Any]] = mapped_column(
                        JSONB,
                        nullable=True)
    price: Mapped[float] = mapped_column(
                        Float,
                        nullable=False)
    is_active:Mapped[bool] = mapped_column(
                        Boolean,
                        nullable=False,
                        server_default=text("True"))
    embedding: Mapped[list[float]] = mapped_column(
                        Vector(384),
                        nullable=False)
    search_vector: Mapped[str] = mapped_column(
                        TSVECTOR,
                        Computed(
                            """
                            to_tsvector(
                                'english'::regconfig,
                                COALESCE(name, '') || ' ' ||
                                COALESCE(description, '') || ' ' ||
                                COALESCE(brand, '') || ' ' ||
                                COALESCE(category, '')
                            )
                            """,
                            persisted=True))
    update_at: Mapped[datetime] = mapped_column(
                        DateTime(timezone=True),
                        server_default=text("now()"))
    created_at:Mapped[datetime] = mapped_column(
                        DateTime(timezone=True),
                        server_default=text("now()"))