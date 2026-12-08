from fastapi import FastAPI

from app.routers import routers_products, routers_search

from contextlib import asynccontextmanager

from app.services import embedding

import logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[
        logging.StreamHandler(), #output logs to console terminal
        logging.FileHandler("app.log") #save to a file
    ]
)

@asynccontextmanager
async def lifespan(app):
    app.state.embedding_services = embedding.EmbeddingService()
    yield

e_comm_app = FastAPI(
    title="e-commerce-setup-and product-search",
    description="an API to add in new products to the ecommerce database, and search products",
    version ="1.0.0",
    lifespan=lifespan
)
routers = [
    routers_products.router,
    routers_search.router
]

for router in routers:
    e_comm_app.include_router(router=router)
