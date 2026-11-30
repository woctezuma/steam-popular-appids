import time

import requests

from disk_utils import get_json_file_name, load_json, save_json


def get_endpoints():
    return ["followers", "peak_ccu", "reviews_total"]


def get_gdc_url(endpoint):
    return f"https://www.gamedatacrunch.com/api/steam/list/all/00/{endpoint}"


def fetch_json_with_retry(url, params=None, max_retries=3, backoff_seconds=2, timeout=30):
    for attempt in range(1, max_retries + 1):
        try:
            response = requests.get(url=url, params=params, timeout=timeout)
        except requests.RequestException as e:
            print(f"Request error (attempt {attempt}/{max_retries}): {e}")
        else:
            if response.ok:
                return response.json()
            print(f"Status code: {response.status_code} (attempt {attempt}/{max_retries})")

        if attempt < max_retries:
            time.sleep(backoff_seconds * attempt)

    raise RuntimeError(f"Failed to fetch {url} after {max_retries} attempts")


def fetch_single_page(endpoint, page_no=1, max_retries=3, backoff_seconds=2):
    print(f"- page {page_no}")

    params = {"count": 100, "page": page_no}
    data = fetch_json_with_retry(
        url=get_gdc_url(endpoint),
        params=params,
        max_retries=max_retries,
        backoff_seconds=backoff_seconds,
    )

    return data


def fetch_from_endpoint(endpoint, num_pages=10, save_to_disk=True, max_retries=3, backoff_seconds=2):
    fname = get_json_file_name(endpoint, num_pages)

    try:
        ranking = load_json(fname=fname)
    except FileNotFoundError:
        print(f"Fetching {endpoint} for {num_pages} pages")

        ranking = list()

        for i in range(num_pages):
            page_data = fetch_single_page(
                endpoint,
                page_no=i + 1,
                max_retries=max_retries,
                backoff_seconds=backoff_seconds,
            )
            ranking += page_data["ranks"]

        if save_to_disk:
            save_json(data=ranking, fname=fname)

    return ranking


def fetch_from_every_endpoint(endpoints=None, num_pages=10, max_retries=3, backoff_seconds=2):
    if endpoints is None:
        endpoints = get_endpoints()

    rankings = dict()

    for keyword in endpoints:
        rankings[keyword] = fetch_from_endpoint(
            endpoint=keyword,
            num_pages=num_pages,
            max_retries=max_retries,
            backoff_seconds=backoff_seconds,
        )

    return rankings
