"""Offline tests for the Chicago health data client."""

import json
import unittest
from unittest.mock import patch

from code.health_atlas import ChicagoHealthAtlasClient, HealthAtlasAPIError


class FakeResponse:
    def __init__(self, body: bytes):
        self.body = body

    def __enter__(self):
        return self

    def __exit__(self, *_args):
        return False

    def read(self):
        return self.body


class ChicagoHealthAtlasClientTests(unittest.TestCase):
    def setUp(self):
        self.client = ChicagoHealthAtlasClient("abcd-1234", app_token="test-token")

    @patch("code.health_atlas.client.urlopen")
    def test_query_returns_records_and_sets_token(self, mock_urlopen):
        mock_urlopen.return_value = FakeResponse(b'[{"area":"Loop","rate":12}]')
        result = self.client.query(filters={"area": "Loop"}, limit=5, offset=10)
        self.assertEqual(result, [{"area": "Loop", "rate": 12}])
        request = mock_urlopen.call_args.args[0]
        self.assertEqual(request.get_header("X-app-token"), "test-token")
        self.assertIn("%24limit=5", request.full_url)
        self.assertIn("%24offset=10", request.full_url)
        self.assertIn("area+%3D+%27Loop%27", request.full_url)

    @patch("code.health_atlas.client.urlopen")
    def test_filter_literal_escapes_quotes(self, mock_urlopen):
        mock_urlopen.return_value = FakeResponse(b"[]")
        self.client.query(filters={"area": "O'Brien"})
        self.assertIn("O%27%27Brien", mock_urlopen.call_args.args[0].full_url)

    def test_rejects_bad_dataset_and_pagination(self):
        with self.assertRaises(ValueError):
            ChicagoHealthAtlasClient("not-a-resource-id")
        with self.assertRaises(ValueError):
            self.client.query(limit=0)
        with self.assertRaises(ValueError):
            self.client.query(offset=-1)

    def test_rejects_invalid_filter_column(self):
        with self.assertRaises(ValueError):
            self.client.query(filters={"area OR 1=1": "x"})

    @patch("code.health_atlas.client.urlopen")
    def test_rejects_non_array_response(self, mock_urlopen):
        mock_urlopen.return_value = FakeResponse(json.dumps({"error": "no"}).encode())
        with self.assertRaises(HealthAtlasAPIError):
            self.client.query()

    @patch("code.health_atlas.client.urlopen")
    def test_invalid_json_has_stable_error(self, mock_urlopen):
        mock_urlopen.return_value = FakeResponse(b"not json")
        with self.assertRaisesRegex(HealthAtlasAPIError, "invalid JSON"):
            self.client.query()


if __name__ == "__main__":
    unittest.main()
