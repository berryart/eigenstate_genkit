import unittest

from app.cvm_chain_adapter import CvmChainRequest, run_cvm_chain_request


class CvmChainAdapterTest(unittest.TestCase):
    def test_append_clause_uses_documented_object_contract(self) -> None:
        response = run_cvm_chain_request(
            CvmChainRequest(
                words=["ветер", "дул", "камень"],
                operation="append_clause",
                payload={
                    "clause": {
                        "tokens": [
                            {"text": "камень", "kind": "noun"},
                            {"text": "стоял", "kind": "verb"},
                            {"text": "река", "kind": "noun"},
                        ]
                    }
                },
            )
        )

        self.assertTrue(response.accepted)
        self.assertEqual(
            response.message,
            "chain: ветер дул камень but камень стоял река",
        )
        self.assertEqual(
            response.words,
            ["ветер", "дул", "камень", "but", "камень", "стоял", "река"],
        )

    def test_similarity_query_stays_distinct_from_strict_query(self) -> None:
        payload = {
            "query": {
                "tokens": [
                    {"hole": True, "kinds": ["noun"]},
                    {"text": "ветер", "kind": "noun"},
                ]
            }
        }

        similar = run_cvm_chain_request(
            CvmChainRequest(
                words=["ветер", "дул", "сильный", "юг"],
                operation="similar_query",
                payload=payload,
                limit=2,
            )
        )
        strict = run_cvm_chain_request(
            CvmChainRequest(
                words=["ветер", "дул", "сильный", "юг"],
                operation="strict_query",
                payload=payload,
            )
        )

        self.assertIn("results:", similar.message)
        self.assertEqual(strict.message, "reject: unsupported clause query shape")


if __name__ == "__main__":
    unittest.main()
