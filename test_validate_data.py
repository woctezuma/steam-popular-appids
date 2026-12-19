import unittest

import validate_data


def make_game_list(num_apps):
    return [{"id": app_id, "name": f"Game {app_id}", "rank": app_id} for app_id in range(num_apps)]


class ValidateGameListTest(unittest.TestCase):
    def test_valid_list(self):
        self.assertEqual(validate_data.validate_game_list(make_game_list(3)), 3)

    def test_empty_list_rejected(self):
        with self.assertRaises(ValueError):
            validate_data.validate_game_list([])

    def test_non_list_rejected(self):
        with self.assertRaises(ValueError):
            validate_data.validate_game_list({"id": 10})

    def test_malformed_entry_rejected(self):
        with self.assertRaises(ValueError):
            validate_data.validate_game_list([{"id": 10, "name": "Ten"}])

    def test_drastic_shrink_rejected(self):
        with self.assertRaises(ValueError):
            validate_data.validate_game_list(make_game_list(10), previous=make_game_list(100))

    def test_modest_shrink_allowed(self):
        num_apps = validate_data.validate_game_list(make_game_list(80), previous=make_game_list(100))
        self.assertEqual(num_apps, 80)

    def test_growth_allowed(self):
        num_apps = validate_data.validate_game_list(make_game_list(120), previous=make_game_list(100))
        self.assertEqual(num_apps, 120)


if __name__ == "__main__":
    unittest.main()
