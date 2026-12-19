import argparse

from disk_utils import load_json


def validate_game_list(game_list, previous=None, min_retention=0.5):
    if not isinstance(game_list, list) or len(game_list) == 0:
        raise ValueError("Game list is empty or not a list")

    for app in game_list:
        if not isinstance(app, dict) or not {"id", "name", "rank"}.issubset(app):
            raise ValueError(f"Malformed entry: {app!r}")

    if previous:
        if len(game_list) < min_retention * len(previous):
            raise ValueError(
                "Game list shrank from {} to {} entries".format(len(previous), len(game_list))
            )

    return len(game_list)


def parse_args(argv=None):
    parser = argparse.ArgumentParser(description="Validate the exported game list before committing it.")
    parser.add_argument("fname", help="path to the exported game-list.json")
    parser.add_argument(
        "--previous",
        default=None,
        help="path to the previously committed game-list.json (optional)",
    )
    return parser.parse_args(argv)


def main(argv=None):
    args = parse_args(argv)

    game_list = load_json(args.fname)

    try:
        previous = load_json(args.previous) if args.previous else None
    except FileNotFoundError:
        previous = None

    num_apps = validate_game_list(game_list, previous=previous)
    print(f"OK: {args.fname} has {num_apps} entries")

    return


if __name__ == "__main__":
    main()
