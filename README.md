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
    3. In order not to waste redis memory, only a single cache key is used for all fallback product searches.

## Caching
Caching is applied to both hybrid and fallback search options for the following purposes: Speed, and optimization of database resources.

1. Hybrid Search Caching
    1. Since hybrid search requires to run both exact keyword search and a semantic keyword search, it would take a lot of time process everything. Results under the Performance section is showed the difference with varying cache hit rates.
2. Fallback Search Caching
    1. Only a singular key is being used for this cache. Since all None results from hybrid cache will go to the same fallback option products, it would make sense to only use a single key. 
        1. By using only a single key, we save a lot of memory in Redis, and can allocate the remaining memory for other hybrid searches.

Cache eviction is done by doing a Least Recently Used type to clean up any old data.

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

An evaluation function has been applied to test the performance of the caching function, a *sample size of 500* for each test is being done to check the speed and efficiency of the hybrid search system, with varying cache hit rates. The experiment will be broken down by hybrid and fallback options. 

Note: Hit rates in this case are all assumptions because there is not enough data to know the actual cache hit rate.

These are the results:

### Hybrid Search Performance
Baseline execution time whith 0% cache hit: 509.28 ms
 
| Hybrid Cache Hit Rate | Execution Time | % Difference |
| :--- | :--- | :--- |
| 10.0% | 493.84 ms | 3.12% |
| 20.0% | 485.00 ms | 4.76% |
| 30.0% | 439.08 ms | 13.78% |
| 40.0% | 424.87 ms| 16.57% |
| 50.0% | 212.41 ms | 58.29% |
| 100.0% | 4.44 ms | 99.10% |

It is only when the hybrid cache hit rate is at 30% do we see any substantial improvement in performance which is at 30%. Nearly 60% of savings when there is a cache hit rate of 50%. In order to better improve this function, we would need real data to optimze this section.

### Fallback Search Performance

Baseline exeuction time with 0% cache hit rate for fallback search: 628.80 s

| Fallback Cache Hit Rate | Execution Time | % Difference |
| :--- | :--- |:--- |
| 10.0% | 543.81 ms | 13.51% |
| 15.0% | 556.43 ms | 11.51% |
| 20.0% | 514.85 ms | 18.12% |
| 25.0% | 507.32 ms| 19.32% |
| 30.0% | 534.73 ms| 14.96% |
| 100.0% | 473.97 ms| 24.62% |


Baseline search results for fallback option is at 628 ms, but does not show any major improvement from 10% to 30%. This is mainly due to the operational cost to run and implies that it is not very heavy to compute for the fallback search.

#### Is it still worth it?

Despite having a small difference in between cache hits and misses, it is still important to use caching for the fallback option mainly because it eases up the usage of the database, and gives more space for other database operations.

## Running the System

### 1. Build and start the application

Build the Docker image and start the application containers in the background:

```bash
docker compose up -d --build
```

### 2. Run the test suite

Execute the test suite inside the `web` container:

```bash
docker compose exec web python -m pytest -v
```

The `-v` flag enables verbose output, displaying individual test names and their results.

### 3. Stop the application

Stop and remove the running containers:

```bash
docker compose down
```