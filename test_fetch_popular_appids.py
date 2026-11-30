import json
import os
import tempfile
import unittest
from unittest import mock

import fetch_popular_appids as fpa

RANKINGS = {
    "followers": [{"steam_appid": "10"}, {"steam_appid": "20"}, {"steam_appid": "30"}],
    "peak_ccu": [{"steam_appid": "10"}, {"steam_appid": "20"}, {"steam_appid": "30"}],
    "reviews_total": [{"steam_appid": "10"}, {"steam_appid": "20"}, {"steam_appid": "30"}],
}


class AggregateTest(unittest.TestCase):
    def test_aggregate_top_app_ids(self):
        endpoints = list(RANKINGS.keys())

        app_ids = fpa.aggregate_top_app_ids(endpoints, RANKINGS, num_apps=2)

        self.assertEqual(app_ids, [10, 20])

    def test_get_best_ranks(self):
        rankings = {
            "followers": [{"steam_appid": "30"}, {"steam_appid": "20"}, {"steam_appid": "10"}],
            "peak_ccu": [{"steam_appid": "10"}, {"steam_appid": "30"}],
            "reviews_total": [],
        }

        self.assertEqual(fpa.get_best_ranks(rankings), {30: 1, 20: 2, 10: 1})


class ExportTest(unittest.TestCase):
    def test_export_sorted_by_popularity_and_filtered(self):
        rankings = {
            "followers": [{"steam_appid": "30"}, {"steam_appid": "10"}, {"steam_appid": "20"}],
        }
        snapshot = {
            "response": {
                "apps": [
                    {"appid": 10, "name": "Ten"},
                    {"appid": 20, "name": "Twenty"},
                    {"appid": 30, "name": "Thirty"},
                    {"appid": 40, "name": "Forty"},
                ]
            }
        }

        with mock.patch.object(fpa, "load_snapshot", return_value=snapshot):
            exported = fpa.export_data_for_webapp({10, 20, 30}, rankings)

        self.assertEqual([app["id"] for app in exported], [30, 10, 20])
        self.assertEqual(exported[0], {"id": 30, "name": "Thirty", "rank": 1})


class ParseArgsTest(unittest.TestCase):
    def test_defaults(self):
        args = fpa.parse_args([])
        self.assertEqual(args.num_pages, 50)
        self.assertEqual(args.num_apps, 3000)
        self.assertFalse(args.save_to_disk)

    def test_custom_values(self):
        args = fpa.parse_args(["--num-pages", "10", "--num-apps", "500", "--save-to-disk"])
        self.assertEqual(args.num_pages, 10)
        self.assertEqual(args.num_apps, 500)
        self.assertTrue(args.save_to_disk)


class MainTest(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.TemporaryDirectory()
        self.prev_cwd = os.getcwd()
        os.chdir(self.tmpdir.name)
        os.makedirs("data")

    def tearDown(self):
        os.chdir(self.prev_cwd)
        self.tmpdir.cleanup()

    def test_main_end_to_end(self):
        rankings = {"followers": [{"steam_appid": "20"}, {"steam_appid": "10"}]}
        snapshot = {
            "response": {
                "apps": [
                    {"appid": 10, "name": "Ten"},
                    {"appid": 20, "name": "Twenty"},
                    {"appid": 99, "name": "Other"},
                ]
            }
        }

        with mock.patch.object(fpa, "get_endpoints", return_value=["followers"]), mock.patch.object(
            fpa, "fetch_from_every_endpoint", return_value=rankings
        ), mock.patch.object(fpa, "load_snapshot_app_ids", return_value=[10, 20, 99]), mock.patch.object(
            fpa, "load_snapshot", return_value=snapshot
        ):
            fpa.main(["--num-pages", "1", "--num-apps", "2"])

        with open("data/game-list.json", "r", encoding="utf8") as f:
            exported = json.load(f)
        self.assertEqual([app["id"] for app in exported], [20, 10])

        with open("data/intersected_app_ids.json", "r", encoding="utf8") as f:
            self.assertEqual(sorted(json.load(f)), [10, 20])


if __name__ == "__main__":
    unittest.main()
