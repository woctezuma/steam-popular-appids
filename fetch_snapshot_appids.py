import os
import time

from disk_utils import load_json, get_snapshot_fname, save_json
from download_utils import fetch_json_with_retry

CACHE_MAX_AGE_SECONDS = 7 * 24 * 3600


def get_app_list_url():
    return "https://api.steampowered.com/IStoreService/GetAppList/v1/"


def get_snapshot_url():
    fname = get_snapshot_fname()
    return f"https://raw.githubusercontent.com/woctezuma/steam-store-snapshots/main/{fname}"


def fetch_live_app_list(max_pages=100):
    apps = list()
    params = None

    for _ in range(max_pages):
        data = fetch_json_with_retry(url=get_app_list_url(), params=params)
        response = data.get("response", {})

        apps += response.get("apps", [])

        if not response.get("have_more_results"):
            return {"response": {"apps": apps}}

        params = {"last_appid": response.get("last_appid")}

    raise RuntimeError(f"Live app list still incomplete after {max_pages} pages")


def download_snapshot():
    print("Downloading the live app list from the Steam API")

    try:
        data = fetch_live_app_list()
    except RuntimeError:
        print("Falling back to the GitHub snapshot")
        data = fetch_json_with_retry(url=get_snapshot_url())

    print("Downloaded {} apps".format(len(data["response"]["apps"])))
    save_json(data, get_snapshot_fname())

    return data


def is_cache_fresh(fname, max_age_seconds=CACHE_MAX_AGE_SECONDS):
    try:
        age_seconds = time.time() - os.path.getmtime(fname)
    except FileNotFoundError:
        return False
    return age_seconds <= max_age_seconds


def load_snapshot(max_age_seconds=CACHE_MAX_AGE_SECONDS):
    fname = get_snapshot_fname()

    if is_cache_fresh(fname, max_age_seconds=max_age_seconds):
        return load_json(fname)

    return download_snapshot()


def load_snapshot_app_ids():
    data = load_snapshot()
    all_known_app_ids = [int(app["appid"]) for app in data["response"]["apps"]]

    return all_known_app_ids


if __name__ == "__main__":
    all_known_app_ids = load_snapshot_app_ids()
    print(len(all_known_app_ids))
