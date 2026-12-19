# Steam Popular AppIDs

This repository contains Python code to fetch a list of popular Steam appIDs.

I have a comprehensive list of ~30k appIDs, but my [web app][steam-autocomplete] struggles with it. My objective with
this repository is to shorten the list by filtering out the less popular appIDs.

## Requirements

- Install the latest version of [Python 3.X](https://www.python.org/downloads/).
- Install the required packages:

```bash
pip install -r requirements.txt
```

## Usage

To fetch a list of popular Steam appIDs, run:

```bash
python fetch_popular_appids.py
```

Optional arguments:

```bash
python fetch_popular_appids.py --num-pages 50 --num-apps 3000 --save-to-disk
```

- `--num-pages`: number of ranking pages fetched per endpoint (100 apps per page, default: 50)
- `--num-apps`: number of top apps kept per endpoint before aggregation (default: 3000)
- `--save-to-disk`: also save the aggregated appIDs to `data/app_ids.json` and `data/app_ids.npy`

The list of known appIDs (with names) is downloaded from the [Steam API][steam-api] (`IStoreService/GetAppList`), with a fallback to the [snapshot][steam-snapshot] hosted on GitHub. The downloaded file is cached as `data/IStoreService.json` for 7 days; a stale cache is refreshed automatically on the next run.

## Output

The script writes the following files to the `data/` folder:

- `data/game-list.json`: the games to suggest in the web app, sorted by popularity (best rank across endpoints), as a list of `{"id", "name", "rank"}` objects
- `data/app_ids.json` / `data/app_ids.npy`: the aggregated popular appIDs (only with `--save-to-disk`)
- `data/intersected_app_ids.json` / `data/intersected_app_ids.npy`: the popular appIDs intersected with the known appIDs (local only, not committed)
- `data/<endpoint>_<num_pages>.json`: cached rankings per endpoint (e.g. `followers_50.json`)

Local caches (`data/IStoreService.json`, `data/intersected_app_ids.*`) are gitignored and regenerated on demand.

A [GitHub Actions workflow][workflow-update] refreshes the data every week. Before committing, it runs the unit tests and validates the exported game list with `validate_data.py` (non-empty, well-formed entries, and no drastic shrink compared to the previous export), so a partial fetch cannot overwrite the committed data.

## Testing

Unit tests (no network access required, HTTP calls are mocked) can be run with:

```bash
python -m unittest discover -v
```

## References

- [`steam-store-snapshots`][steam-snapshot]: a comprehensive list of appIDs downloaded in January 2021
- [`gamedatacrunch`][github-gdc]@[PyPI][pypi-gdc]: an API to download data through [GameDataCrunch API][web-gdc]
- [`steam-svelte-autocomplete`][steam-autocomplete]: a single-page app in Svelte to suggest completion of game names

[steam-snapshot]: <https://github.com/woctezuma/steam-store-snapshots>

[steam-api]: <https://api.steampowered.com/IStoreService/GetAppList/v1/>

[workflow-update]: <https://github.com/woctezuma/steam-popular-appids/actions/workflows/update-data.yml>

[github-gdc]: <https://github.com/woctezuma/gamedatacrunch>

[pypi-gdc]: <https://pypi.org/project/gamedatacrunch/>

[web-gdc]: <https://www.gamedatacrunch.com/>

[steam-autocomplete]: <https://github.com/woctezuma/steam-svelte-autocomplete>
