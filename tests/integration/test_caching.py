import pytest

from app.cache import cache_service

@pytest.mark.integration
class TestCacheFuncs:
    @pytest.mark.parametrize(
        "prefix, cache_key, value, ttl",
        [
            ("sample_1", "cache_2", ["aksjdh", "daskjn"], 20),
            ("sample_2", "cache_5", ["dsf", "iqopwe"], 30),
            ("sample_7", "cache_123", ["askjd", "eioeio"], 123)
        ]
    )
    def test_valid_input(self, prefix, cache_key, value, ttl):
        result = cache_service.create_cache(prefix=prefix,
                                            cache_key=cache_key,
                                            value=value,
                                            ttl=ttl)

        assert result == True

        cache_data = cache_service.retrieve_cache(prefix=prefix,
                                                  cache_key=cache_key)

        assert cache_data == value

    

    
