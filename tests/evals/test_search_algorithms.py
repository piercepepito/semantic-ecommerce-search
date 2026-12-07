"""
Recall@K 
1. how many of the relevant products your search engine succesfully retrieved
2. Did we find the most relevant products
Precision@K
1. how many of the products you serached are relevant
2. are the products we're showing are actually relevant
MRR - Mean Reciprocal Rank
1. How high the first relevant results appears
2. The closer the MRR is to 1, then the better the search engine is showing relevant products at the top

Case 1:
1. Query: A sleeveless shirt for everyday casual or summer wear
2. UUIDS: ["b649cc99-b377-4bb2-9759-2d28ff8630f2",
            "2fa44a10-3c84-46ea-9bbd-c9ab731373b3",
            "f69a897f-bb43-4ee8-8477-2bc5a3fd5229",
            "14cb05ce-9f2d-4f5e-8704-2c09c660e34c",
            "8a15bb10-1a4e-48c9-a9c4-be11b82a8e04",
            "886aaa62-5888-4fe6-8629-2391b16edc22"]

Case 2:
1. Query: A jacket suitable for cold weather
2. UUIDS: ["5b016c9f-7146-465c-9907-d9f34575848a",
            "b49148b7-2169-4530-b42e-b62ce1153f4d",
            "00b3a155-662d-4537-aabb-552908c1cc99",
            "0aaf29bd-efc5-4d42-9827-1787c6a944b9"]

Case 3:
1. Query: Casual and everyday wear for jeans, leggings, or trousers for men and women
2. UUIDS: ["eec31101-7bf8-47a6-8607-4193cadbe13f",
            "6e7eacea-164d-4bbb-89ba-8366e92a8758",
            "cbcc5247-03c6-471a-8460-27699f5dc28e",
            "cc1cddcf-400b-412d-8d02-591de1a6f832",
            "0f87c2b1-67fa-423d-85a1-9ca0d618a8c3",]
"""

import pytest

from app.services.search_products import semantic_search_product, hybrid_product_search

from tests.evals import metrics

from app.database.models import EvalsProducts
from uuid import UUID

from statistics import mean

class TestSemanticSearchEval:
    def test_eval_performance(self,
                              create_session):
        """
        Evals by taking the Recall, Precision, and MRR to check on the 
        performance of the semantic search engine
        """
        eval_set = [
            ("A sleeveless shirt for everyday casual or summer wear",
            [
                UUID("b649cc99-b377-4bb2-9759-2d28ff8630f2"),
                UUID("2fa44a10-3c84-46ea-9bbd-c9ab731373b3"),
                UUID("f69a897f-bb43-4ee8-8477-2bc5a3fd5229"),
                UUID("14cb05ce-9f2d-4f5e-8704-2c09c660e34c"),
                UUID("8a15bb10-1a4e-48c9-a9c4-be11b82a8e04"),
                UUID("886aaa62-5888-4fe6-8629-2391b16edc22")
            ]
            ),
            ("A jacket suitable for cold weather",
            [
                UUID("5b016c9f-7146-465c-9907-d9f34575848a"),
                UUID("b49148b7-2169-4530-b42e-b62ce1153f4d"),
                UUID("00b3a155-662d-4537-aabb-552908c1cc99"),
                UUID("0aaf29bd-efc5-4d42-9827-1787c6a944b9")
            ]
            ),
            ("Casual and everyday wear for jeans, leggings, or trousers for men and women",
             [
                UUID("eec31101-7bf8-47a6-8607-4193cadbe13f"),
                UUID("6e7eacea-164d-4bbb-89ba-8366e92a8758"),
                UUID("cbcc5247-03c6-471a-8460-27699f5dc28e"),
                UUID("cc1cddcf-400b-412d-8d02-591de1a6f832"),
                UUID("0f87c2b1-67fa-423d-85a1-9ca0d618a8c3")
             ]

            )
        ]
        mrr_results = []
        precision_results = []
        recall_results = []
        for search_query, expected_uuids in eval_set:
            product_list = semantic_search_product(search_query=search_query,
                                                model= EvalsProducts,
                                                threshold=0.5,
                                                session=create_session)
            k=len(product_list)

            recall = metrics.compute_recall(products=product_list,
                                            expected_ids=expected_uuids)
            recall_results.append(recall)
            
            precision = metrics.compute_precision(products=product_list,
                                            expected_ids=expected_uuids,
                                            k=k)
            precision_results.append(precision)
            
            mrr = metrics.compute_mrr(products=product_list,
                                    expected_ids=expected_uuids)
            mrr_results.append(mrr)


        print(f"""
        Recall:{round(mean(recall_results),2)}
        Precision:{round(mean(precision_results),2)}
        MRR:{round(mean(mrr_results), 2)}
        """)

        assert 0 < mean(recall_results) < 1
        assert 0 < mean(precision_results) < 1
        assert 0 < mean(mrr_results) < 1

class TestHybridSearch:
    def test_eval_performance(self,
                              create_session):
        """
        Evals by taking the Recall, Precision, and MRR to check on the 
        performance of the semantic search engine
        """
        eval_set = [
            ("A sleeveless shirt for everyday casual or summer wear",
            [
                UUID("b649cc99-b377-4bb2-9759-2d28ff8630f2"),
                UUID("2fa44a10-3c84-46ea-9bbd-c9ab731373b3"),
                UUID("f69a897f-bb43-4ee8-8477-2bc5a3fd5229"),
                UUID("14cb05ce-9f2d-4f5e-8704-2c09c660e34c"),
                UUID("8a15bb10-1a4e-48c9-a9c4-be11b82a8e04"),
                UUID("886aaa62-5888-4fe6-8629-2391b16edc22")
            ]
            ),
            ("A jacket suitable for cold weather",
            [
                UUID("5b016c9f-7146-465c-9907-d9f34575848a"),
                UUID("b49148b7-2169-4530-b42e-b62ce1153f4d"),
                UUID("00b3a155-662d-4537-aabb-552908c1cc99"),
                UUID("0aaf29bd-efc5-4d42-9827-1787c6a944b9")
            ]
            ),
            ("Casual and everyday wear for jeans, leggings, or trousers for men and women",
             [
                UUID("eec31101-7bf8-47a6-8607-4193cadbe13f"),
                UUID("6e7eacea-164d-4bbb-89ba-8366e92a8758"),
                UUID("cbcc5247-03c6-471a-8460-27699f5dc28e"),
                UUID("cc1cddcf-400b-412d-8d02-591de1a6f832"),
                UUID("0f87c2b1-67fa-423d-85a1-9ca0d618a8c3")
             ]

            )
        ]
        mrr_results = []
        precision_results = []
        recall_results = []
        for search_query, expected_uuids in eval_set:
            product_list = hybrid_product_search(session=create_session,
                                                search_query=search_query,
                                                model = EvalsProducts)
            
            k=len(product_list)

            recall = metrics.compute_recall(products=product_list,
                                            expected_ids=expected_uuids)
            recall_results.append(recall)
            
            precision = metrics.compute_precision(products=product_list,
                                            expected_ids=expected_uuids,
                                            k=k)
            precision_results.append(precision)
            
            mrr = metrics.compute_mrr(products=product_list,
                                    expected_ids=expected_uuids)
            mrr_results.append(mrr)


        print(f"""
        Recall:{round(mean(recall_results),2)}
        Precision:{round(mean(precision_results),2)}
        MRR:{round(mean(mrr_results), 2)}
        """)

        assert 0 < mean(recall_results) < 1
        assert 0 < mean(precision_results) < 1
        assert 0 < mean(mrr_results) < 1
    

