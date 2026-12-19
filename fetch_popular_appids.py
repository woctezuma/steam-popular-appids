import argparse

from disk_utils import save_app_ids, save_json, get_data_folder_name
from download_utils import get_endpoints, fetch_from_every_endpoint
from fetch_snapshot_appids import load_snapshot_app_ids, load_snapshot


def aggregate_top_app_ids(endpoints, rankings, num_apps=3000, save_to_disk=False):
    app_ids = set()
    for keyword in endpoints:
        top_ranking = rankings[keyword][:num_apps]

        for app in top_ranking:
            app_id = int(app["steam_appid"])
            app_ids.add(app_id)

        print("[{}] #apps = {}".format(keyword, len(app_ids)))

    print("Total = {}".format(len(app_ids)))

    app_ids = list(sorted(app_ids))

    if save_to_disk:
        save_app_ids(app_ids)

    return app_ids


def get_best_ranks(rankings):
    best_ranks = dict()
    for ranking in rankings.values():
        for position, app in enumerate(ranking):
            app_id = int(app["steam_appid"])
            rank = position + 1
            if app_id not in best_ranks or rank < best_ranks[app_id]:
                best_ranks[app_id] = rank

    return best_ranks


def export_data_for_webapp(intersected_app_ids, rankings):
    snapshot_data = load_snapshot()
    apps = snapshot_data["response"]["apps"]

    best_ranks = get_best_ranks(rankings)

    exported_data = []
    for app in apps:
        app_id = int(app["appid"])
        if app_id in intersected_app_ids:
            exported_data.append({"id": app["appid"], "name": app["name"], "rank": best_ranks.get(app_id)})

    exported_data.sort(key=lambda app: app["rank"] if app["rank"] is not None else float("inf"))

    return exported_data


def parse_args(argv=None):
    parser = argparse.ArgumentParser(description="Fetch a list of popular Steam appIDs.")
    parser.add_argument(
        "--num-pages",
        type=int,
        default=50,
        help="number of ranking pages fetched per endpoint (100 apps per page)",
    )
    parser.add_argument(
        "--num-apps",
        type=int,
        default=3000,
        help="number of top apps kept per endpoint before aggregation",
    )
    parser.add_argument(
        "--save-to-disk",
        action="store_true",
        help="save the aggregated appIDs to disk",
    )
    return parser.parse_args(argv)


def main(argv=None):
    args = parse_args(argv)

    endpoints = get_endpoints()
    rankings = fetch_from_every_endpoint(endpoints=endpoints, num_pages=args.num_pages)

    popular_app_ids = aggregate_top_app_ids(
        endpoints=endpoints,
        rankings=rankings,
        num_apps=args.num_apps,
        save_to_disk=args.save_to_disk,
    )

    all_known_app_ids = load_snapshot_app_ids()
    intersected_app_ids = set(all_known_app_ids).intersection(popular_app_ids)

    print("After intersection: {} apps".format(len(intersected_app_ids)))

    save_app_ids(list(intersected_app_ids), "intersected_app_ids")

    exported_data = export_data_for_webapp(intersected_app_ids, rankings)
    print("To export: {} apps".format(len(exported_data)))
    save_json(exported_data, fname=get_data_folder_name() + "game-list.json")

    return


if __name__ == "__main__":
    main()
