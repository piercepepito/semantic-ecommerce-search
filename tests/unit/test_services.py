import pytest

from unittest.mock import Mock, patch

from app.services import embedding, cache_services
from sentence_transformers import util

import time
import numpy as np

from app.core import exceptions

class TestEmbedding:
    @pytest.mark.parametrize(
            "text",
            [
                "A sample text for adding into the embedding model", #normal and expected text
                "The e-commerce website has over 3,000,000 items and 20,000 sellers", #numbers
                "Some worng sellping in the text.", #wrong spelling
                "👍" #an emoji
            ]
    )
    def test_embedding_valid_input(self, text):
        embedding_service = embedding.EmbeddingService()
        result = embedding_service.create_embedding(text=text)

        assert isinstance(result, np.ndarray)
        assert result.shape[0] == 384

    @pytest.mark.parametrize(
            "invalid_text, expected",
            [
                (None, exceptions.EmbeddingGenerationError),
                ("", exceptions.EmbeddingGenerationError),
                ("   ", exceptions.EmbeddingGenerationError)
            ]
    
    )
    def test_embedding_invalid_input(self, invalid_text, expected):
        embedding_service = embedding.EmbeddingService()

        error_string="Invalid input for embedding model"

        with pytest.raises(expected, match=error_string) as e:
            embedding_service.create_embedding(invalid_text)


    @pytest.mark.parametrize(
            "text_a, text_b, expected_score, compare",
            [
                ("running shoes", "shoes for running", 0.8, None),
                ("jewelry", "lightweight shirt", 0.3, "lt"),
                ("jeans", "baggy jeans", 0.8, None)
            ]
    )
    def test_semantic_similarity(self, text_a, text_b, expected_score, compare):
        embedding_service = embedding.EmbeddingService()

        embedding_a=embedding_service.create_embedding(text_a)
        embedding_b=embedding_service.create_embedding(text_b)

        sim_score = util.cos_sim(embedding_a, embedding_b).item()

        if compare == "lt":
            assert sim_score < expected_score
        else:
            assert sim_score > expected_score

    def test_embedding_performance(self):
        """
        This test will only be used for benchmarking and can be optimized in later development
        """

        text_input = "this is a sample text input for embedding generation"

        embedding_service = embedding.EmbeddingService()

        results = []
        for x in range(20):
            start = time.perf_counter()
            embedding_service.create_embedding(text_input)
            end = time.perf_counter()

            elapsed_time=(end-start)*1_000

            results.append(elapsed_time)


        mean = sum(results)/len(results)
        max_comp = max(results)
        min_comp = min(results)

        print(f"Average embedding time is: {mean} ms")
        print(f"Fastest run: {min_comp} ms")
        print(f"Slowest run: {max_comp} ms")

class TestHashing:
    @pytest.mark.parametrize(
            "user_query",
            [
                ("shoes"), #normal user query
                ("Running Shoes from Nike"), #mix of capital and non cpital letters
                (" Tennis shoes from janik Sinner   ") #add whitespace in between
            ]
    )
    def test_valid_input(self, user_query):

        result = cache_services.create_hash(user_query)

        assert len(result) == 64
        assert isinstance(result, str)
        assert result == cache_services.create_hash(user_query = user_query.strip().lower())
