from tests.evals import metrics

import pytest

from app.database.models import EvalsProducts

class TestEvalMetrics:
    @pytest.mark.parametrize(
        "expected_ids, expected_result",
        [
        (["aaa", "bbb", "ccc", "zzz"], 0.75),
        (["aaa", "ddd", "jjj", "ccc", "yyy", "zzz"], 0.67),
        (["xxx", "yyy", "zzz"], 0),
        (["xxx", "ccc", "yyy", "zzz"], 0.25)
        ]
    )
    def test_recall(self, eval_set_metrics, expected_ids, expected_result):
        recall = metrics.compute_recall(
            products=eval_set_metrics,
            expected_ids=expected_ids)

        assert recall == expected_result

    @pytest.mark.parametrize(
            "expected_ids, k, expected_result",
            [
                (["aaa", "bbb", "ccc"], 10, 0.3),
                (["aaa", "bbb", "ccc", "zzz"], 4, 0.75),
                (["aaa", "xxx", "yyy", "zzz"], 5, 0.2),
                (["xxx", "yyy", "zzz"], 13, 0)
            ]
    )
    def test_precision(self, expected_ids, k, expected_result, eval_set_metrics):
        precision = metrics.compute_precision(
            products=eval_set_metrics,
            expected_ids=expected_ids,
            k=k
        )

        assert expected_result == precision

    @pytest.mark.parametrize(
            "expected_ids, expected_results",
            [
                (["ccc", "bbb"], 0.42),
                (["ddd", "eee"], 0.23),
                (["xxx","yyy", "bbb"], 0.17),
                (["aaa", "bbb", "zzz", "xxx"], 0.38)
            ]
    )
    def test_mrr(self, eval_set_metrics, expected_ids, expected_results):
        mrr = metrics.compute_mrr(
            products= eval_set_metrics,
            expected_ids=expected_ids
        )

        assert mrr == expected_results

        