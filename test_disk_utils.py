import json
import os
import tempfile
import unittest

import numpy as np

import disk_utils


class DiskUtilsTest(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.TemporaryDirectory()
        self.prev_cwd = os.getcwd()
        os.chdir(self.tmpdir.name)
        os.makedirs(disk_utils.get_data_folder_name())

    def tearDown(self):
        os.chdir(self.prev_cwd)
        self.tmpdir.cleanup()

    def test_get_json_file_name(self):
        self.assertEqual(disk_utils.get_json_file_name("followers", 50), "data/followers_50.json")

    def test_json_roundtrip(self):
        disk_utils.save_json([1, 2, 3], "data/test.json")
        self.assertEqual(disk_utils.load_json("data/test.json"), [1, 2, 3])

    def test_save_app_ids_writes_json_and_npy(self):
        disk_utils.save_app_ids([30, 10, 20])

        with open("data/app_ids.json", "r", encoding="utf8") as f:
            self.assertEqual(json.load(f), [30, 10, 20])

        arr = np.load("data/app_ids.npy", allow_pickle=False)
        self.assertEqual(arr.dtype, np.uint32)
        self.assertEqual(arr.tolist(), [30, 10, 20])


if __name__ == "__main__":
    unittest.main()
