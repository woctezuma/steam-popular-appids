import os
import tempfile
import time
import unittest
from unittest import mock

import fetch_snapshot_appids as fsa


class SnapshotTest(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.TemporaryDirectory()
        self.prev_cwd = os.getcwd()
        os.chdir(self.tmpdir.name)
        os.makedirs("data")

    def tearDown(self):
        os.chdir(self.prev_cwd)
        self.tmpdir.cleanup()

    def test_load_snapshot_app_ids_from_cache(self):
        payload = {"response": {"apps": [{"appid": 220, "name": "A"}, {"appid": "730", "name": "B"}]}}
        fsa.save_json(payload, fsa.get_snapshot_fname())

        self.assertEqual(fsa.load_snapshot_app_ids(), [220, 730])

    def test_load_snapshot_uses_fresh_cache(self):
        cached = {"response": {"apps": [{"appid": 1, "name": "Cached"}]}}
        fsa.save_json(cached, fsa.get_snapshot_fname())

        with mock.patch.object(fsa, "fetch_json_with_retry") as m:
            data = fsa.load_snapshot()

        self.assertEqual(data, cached)
        m.assert_not_called()

    def test_load_snapshot_refreshes_stale_cache(self):
        stale = {"response": {"apps": [{"appid": 1, "name": "Stale"}]}}
        live = {"response": {"apps": [{"appid": 2, "name": "Live"}]}}
        fname = fsa.get_snapshot_fname()
        fsa.save_json(stale, fname)
        old = time.time() - (fsa.CACHE_MAX_AGE_SECONDS + 60)
        os.utime(fname, (old, old))

        with mock.patch.object(fsa, "fetch_json_with_retry", return_value=live):
            data = fsa.load_snapshot()

        self.assertEqual(data, live)

    def test_fetch_live_app_list_single_page(self):
        page = {"response": {"apps": [{"appid": 1, "name": "A"}], "have_more_results": False}}

        with mock.patch.object(fsa, "fetch_json_with_retry", return_value=page) as m:
            data = fsa.fetch_live_app_list()

        self.assertEqual(data, {"response": {"apps": [{"appid": 1, "name": "A"}]}})
        self.assertEqual(m.call_count, 1)
        self.assertEqual(m.call_args[1]["params"], None)

    def test_fetch_live_app_list_paginates(self):
        page1 = {"response": {"apps": [{"appid": 1}], "have_more_results": True, "last_appid": 1}}
        page2 = {"response": {"apps": [{"appid": 2}], "have_more_results": False}}

        with mock.patch.object(fsa, "fetch_json_with_retry", side_effect=[page1, page2]) as m:
            data = fsa.fetch_live_app_list()

        self.assertEqual(data["response"]["apps"], [{"appid": 1}, {"appid": 2}])
        self.assertEqual(m.call_count, 2)
        self.assertEqual(m.call_args[1]["params"], {"last_appid": 1})

    def test_download_snapshot_prefers_live_api(self):
        live = {"response": {"apps": [{"appid": 1, "name": "A"}]}}

        with mock.patch.object(fsa, "fetch_json_with_retry", return_value=live) as m:
            data = fsa.download_snapshot()

        self.assertEqual(data, live)
        self.assertEqual(m.call_count, 1)
        self.assertEqual(m.call_args[1]["url"], fsa.get_app_list_url())

    def test_download_snapshot_falls_back_to_github(self):
        github_snapshot = {"response": {"apps": [{"appid": 2, "name": "B"}]}}

        def side_effect(url, **kwargs):
            if url == fsa.get_app_list_url():
                raise RuntimeError("Steam API down")
            return github_snapshot

        with mock.patch.object(fsa, "fetch_json_with_retry", side_effect=side_effect):
            data = fsa.download_snapshot()

        self.assertEqual(data, github_snapshot)


if __name__ == "__main__":
    unittest.main()
