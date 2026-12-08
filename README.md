# E-Commerce Hybrid Search 

## Overview
This portolfio project is a combination of classic product search and an AI powered hybrid search engine that uses both exact keyword search and semantic search to find the closest products based on the user's query. Once products have been retireved by both algorithms, a reranker is being used to find the overall best position of the product by looking at the position on both product search algorithms.

## Architecture

``` mermaid
flowchart TD
    A[Product Request] --> B[FastAPI Product Endpoint]
    B --> C[Product Service]
    C --> D[Preprocess Product Information]
    D --> E[Embedding Service]
    E --> F[Generate 384-dimensional Embedding]
    F --> G[Store Product and Embedding]
    G --> H[(Supabase PostgreSQL)]
    H --> I[Generated Full-text Search Vector]
```

## Tech stack
| Component | Responsibility | 
|---|---:|
| Python | Programming Language |
| FastAPI | API Framework |
| Supabase | PostgreSQL database |
| Alembic | Database migration |
| SQLAlchemy | ORM SQL Operations |
| SentenceTransformer | Vector Embedding (MiniLM-L6-v2) |
| pgvector | Vector Search |
| HNSW | Vector Index |
| GIN | Exact Search Index |
| Docker | Containerization |

## Search Implementation

The configuration of the search algorithm is broken down into 4 main parts:
1. Exact Keyword Match
    1. It uses keywords from the user's search query to find out the items that are closest to it
    2. To optimize the speed of the algorithm, a search vector is added as a new column that would be created whenever a new
        product is being added or edited
    3. Once the search vector is added, it is being indexed using GIN to mazimize speed
2. Semantic Search
    1. Instead of using keywords, it uses the meaning of the query and finds the closest to the user's question
    2. Similar to exact keyword match, whenever a product is being created or edited, an embedding vector is being used
        1. The embedding vector is then being indexed using HNSW as the optimizer
3. Hybrid Search
    1. Combines the results of both Exact and Semantic Search through the use of Reciprocal Rank Fusion
    2. Since the metrics for semantic search (cosine distance), and keyword search (tsrank) are different, Reciprocal Rank Fusion is used.
        1. The idea behind Reciprocal Rank Fusion is to get the overall mean rank between the position of the product on both search algorithms.
        2. Once the products have been reranked, the computed RRF is being used to sort out the products.
4. Fallback Search Option
    1. In case the user query doesn't match any products on both the semantic and exact keyword search, then a fallback option is used.
    2. Since this is a portoflio project, and the data being added is only the datetime it is being created, this is being used as the fallback.

## Evaluation

The performance of the hybrid search system is mainly broken down into 2 systems which are the following:
1. Semantic Search
2. Hybrid Search

The exact keyword algorithm did not have any evals mainly because it has an exact keyword search and the results are deterministic.

Metrics being used to evaluate the performance of both search algorithms are as follows:
1. Recall - it checks how many of the items that have been found by the algorithm vs the actual items that should show up
2. Precision - out of the items that have been returned, how many of them are actually relevant
3. Mean Reciprocal Rank - Of thos relevant items, how many of them can be found near at the top ranks

### Search Evaluation Results

| Search Method | Recall | Precision | MRR |
|---|---:|---:|---:|
| Hybrid Search | 0.61 | 0.64 | 0.27 |
| Semantic Search | 0.53 | 0.58 | 0.29 |

This shows that overall, the hybrid search has improved on both Recall and Precision metrics, while retaining similar numbers for MRR.
The metrics can be further improved with hyper parameter optimization and a larger test eval set.

## Performance