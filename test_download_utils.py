import os
import tempfile
import unittest
from unittest import mock

import download_utils


def make_response(ok=True, payload=None, status_code=200):
    response = mock.Mock()
    response.ok = ok
    response.status_code = status_code
    response.json.return_value = payload if payload is not None else {}
    return response


class UrlTest(unittest.TestCase):
    def test_get_endpoints(self):
        self.assertEqual(download_utils.get_endpoints(), ["followers", "peak_ccu", "reviews_total"])

    def test_get_gdc_url(self):
        self.assertEqual(
            download_utils.get_gdc_url("peak_ccu"),
            "https://www.gamedatacrunch.com/api/steam/list/all/00/peak_ccu",
        )


class FetchTest(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.TemporaryDirectory()
        self.prev_cwd = os.getcwd()
        os.chdir(self.tmpdir.name)
        os.makedirs("data")

    def tearDown(self):
        os.chdir(self.prev_cwd)
        self.tmpdir.cleanup()

    def test_fetch_single_page_returns_ranks(self):
        payload = {"ranks": [{"steam_appid": "220"}]}

        with mock.patch("requests.get", return_value=make_response(True, payload)) as m:
            data = download_utils.fetch_single_page("followers", page_no=1)

        self.assertEqual(data, payload)
        _, kwargs = m.call_args
        self.assertEqual(kwargs["params"], {"count": 100, "page": 1})

    def test_fetch_single_page_retries_then_succeeds(self):
        responses = [make_response(False, status_code=503), make_response(True, {"ranks": []})]

        with mock.patch("requests.get", side_effect=responses), mock.patch("download_utils.time.sleep"):
            data = download_utils.fetch_single_page("followers", max_retries=2, backoff_seconds=0)

        self.assertEqual(data, {"ranks": []})

    def test_fetch_single_page_raises_after_retries(self):
        with mock.patch("requests.get", return_value=make_response(False, status_code=500)), mock.patch(
            "download_utils.time.sleep"
        ) as sleep:
            with self.assertRaises(RuntimeError):
                download_utils.fetch_single_page("followers", max_retries=2, backoff_seconds=0)

        self.assertEqual(sleep.call_count, 1)

    def test_fetch_from_endpoint_fetches_and_caches(self):
        payload = {"ranks": [{"steam_appid": "1"}]}

        with mock.patch("requests.get", return_value=make_response(True, payload)) as m:
            ranking = download_utils.fetch_from_endpoint("followers", num_pages=2)

        self.assertEqual(ranking, [{"steam_appid": "1"}, {"steam_appid": "1"}])
        self.assertEqual(m.call_count, 2)

        with mock.patch("requests.get") as m_cached:
            ranking_cached = download_utils.fetch_from_endpoint("followers", num_pages=2)

        self.assertEqual(ranking_cached, ranking)
        m_cached.assert_not_called()

    def test_fetch_from_every_endpoint(self):
        payload = {"ranks": [{"steam_appid": "1"}]}

        with mock.patch("requests.get", return_value=make_response(True, payload)):
            rankings = download_utils.fetch_from_every_endpoint(num_pages=1)

        self.assertEqual(sorted(rankings.keys()), ["followers", "peak_ccu", "reviews_total"])
        for ranking in rankings.values():
            self.assertEqual(ranking, [{"steam_appid": "1"}])


if __name__ == "__main__":
    unittest.main()
