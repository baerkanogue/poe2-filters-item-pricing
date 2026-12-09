import os
import time
import json
import requests as req
from typing import Any
from pathlib import Path
from pprint import pformat
from dataclasses import dataclass

CACHE_TYPES_PATH = Path(".cache", "types")
MINUTES_COOLDOWN: int = 5
USER_AGENT: str = "baerkanogue@gmail.com"

is_cooldown_done: bool = False
cooldown_error: str = "API cooldown while ressources not downloaded."


@dataclass
class Item:
    id_name: str
    pretty_name: str
    value: float
    icon: str | Path | None


@dataclass
class Report:
    items: list[Item]
    league_name: str


@dataclass
class LeagueInfo:
    id_name: str
    pretty_name: str


def get_report() -> Report | None:
    global is_cooldown_done
    create_cache_dirs()

    is_cooldown_done = not is_in_cooldown()

    types: list[str] = [
        "Currency",
        "Fragments",
        "Abyss",
        "LineageSupportGems",
        "Essences",
        "SoulCores",
        "Idols",
        "Runes",
        "Ritual",
        "Expedition",
        "Delirium",
        "Breach",
        "Verisium",
    ]

    league_info: LeagueInfo | None = get_league_info()
    if not league_info:
        return
    items: list[Item] = get_items(league_info.id_name, types)
    items = sort_normalize_and_scale_values(items)

    get_icons(items)

    return Report(items, league_info.pretty_name)


def get_items(league_id: str, types_id: list[str]) -> list[Item]:
    item_values: list[Item] = []
    divine_exchange_rate: dict[str, float] = {}

    for type_id in types_id:
        type_json: Any = get_type_json(league_id, type_id)

        if type_id == "Currency":
            divine_exchange_rate = {
                "exalted": type_json["core"]["rates"]["exalted"],
                "chaos": type_json["core"]["rates"]["chaos"],
            }

        with open(types_cache_path(f"{type_id}"), "w") as file:
            file.write(pretty_json(type_json))

        for index, data in enumerate(type_json["lines"]):
            new_item: Item = Item(
                id_name=data["id"],
                pretty_name=type_json["items"][index]["name"],
                value=convert_div_value(
                    data["primaryValue"], "exalted", divine_exchange_rate
                ),
                icon=type_json["items"][index].get("image"),
            )
            item_values.append(new_item)

    return [item for item in item_values if item.value > 0]


def sort_normalize_and_scale_values(items: list[Item]) -> list[Item]:
    print("Processing item values...")
    res_values: list[Item] = sorted(
        items,
        key=lambda item: item.value,
        reverse=True,
    )

    NORMALIZE_BIAS: int = 1_000_000
    normalize_scale: float = 0.0
    for index, item in enumerate(res_values):
        value: float = item.value
        if index == 0:
            normalize_scale = value

        normalized_value: float = value * NORMALIZE_BIAS / normalize_scale
        res_values[index].value = normalized_value

    with open(Path(".cache", "items_objects"), "w") as file:
        file.write(pformat(res_values, sort_dicts=False))
    return res_values


def convert_div_value(
    value: float, new_type: str, exchange_rate: dict[str, float]
) -> float:
    return value * exchange_rate[new_type]


def types_cache_path(cache_name: str) -> Path:
    return Path(".cache", "types", f"{cache_name.lower()}")


def get_type_json(league_id: str, type_id: str) -> Any:
    etags: dict[str, str] = load_etags()
    type_etag: str = etags.get(type_id, "")

    headers: dict[str, str] = {}
    headers["User-Agent"] = USER_AGENT
    if type_etag:
        headers["If-None-Match"] = type_etag

    type_address: str = (
        f"https://poe.ninja/poe2/api/economy/exchange/current/overview?league={league_id}&type={type_id}"
    )

    cache_path: Path = Path(CACHE_TYPES_PATH, f"{type_id.lower()}")
    if not is_cooldown_done:
        if not cache_path.exists():
            raise Exception(cooldown_error)

        print(f"[COOLDOWN] Fetching {type_id.lower()} info...")
        with open(cache_path, "r") as file:
            return json.load(file)

    try:
        response: req.Response = req.get(type_address, headers=headers, timeout=15)

        status_code: int = response.status_code
        print(f"[{status_code}] Fetching {type_id.lower()} info...")
        response.raise_for_status()

        if status_code == 304:
            with open(Path(CACHE_TYPES_PATH, f"{type_id.lower()}"), "r") as file:
                return json.load(file)

        elif status_code == 200:
            etags[type_id] = response.headers.get("ETag", "")
            with open(Path(".cache", "etags.json"), "w") as file:
                file.write(pretty_json(etags))
            return response.json()

    except req.HTTPError as error:
        raise error


def get_league_info() -> LeagueInfo | None:
    etags: dict[str, str] = load_etags()
    league_etag: str = etags.get("Leagues", "")
    leagues_info_address: str = "https://poe.ninja/poe2/api/economy/leagues"
    leagues_cache_path = Path(".cache", "leagues")

    headers: dict[str, str] = {}
    headers["User-Agent"] = USER_AGENT
    if league_etag:
        headers["If-None-Match"] = league_etag

    if not is_cooldown_done:
        if not leagues_cache_path.exists():
            raise Exception(cooldown_error)
        print(f"[COOLDOWN] Fetching current league info...")
        return read_cached_league_info(leagues_cache_path)

    try:
        response: req.Response = req.get(
            leagues_info_address, headers=headers, timeout=15
        )

        status_code: int = response.status_code
        print(f"[{status_code}] Fetching current league info...")
        response.raise_for_status()

        if status_code == 304:
            return read_cached_league_info(leagues_cache_path)

        elif status_code == 200:
            etags["Leagues"] = response.headers.get("ETag", "")
            with open(Path(".cache", "etags.json"), "w") as file:
                file.write(pretty_json(etags))

            with open(leagues_cache_path, "w") as file:
                file.write(pretty_json(response.json()))

            return LeagueInfo(
                response.json()[0].get("id"), response.json()[0].get("name")
            )

    except req.HTTPError as error:
        raise (error)


def create_cache_dirs() -> None:
    paths: list[Path] = [CACHE_TYPES_PATH, Path("icons")]
    for path in paths:
        if not path.exists():
            os.makedirs(path)


def load_etags() -> dict[str, str]:
    etags_path = Path(".cache", "etags.json")
    if not etags_path.exists():
        return {}

    with open(etags_path, "r") as file:
        return json.load(file)


def pretty_json(json_data: Any) -> str:
    return json.dumps(json_data, indent=2)


def read_cached_league_info(leagues_cache_path: Path) -> LeagueInfo:
    with open(leagues_cache_path, "r") as file:
        cached_data: Any = json.load(file)
    return LeagueInfo(cached_data[0].get("id"), cached_data[0].get("name"))


def is_in_cooldown() -> bool:
    timestamp = time.time()
    time_cache_path = Path(".cache", "time")
    seconds_cooldown: int = MINUTES_COOLDOWN * 60

    print(f"[{time.asctime()}] Starting execution...")
    if not time_cache_path.exists():
        with open(time_cache_path, "w") as file:
            file.write(str(timestamp))
            return False

    with open(time_cache_path, "r") as file:
        last_timestamp: float = float(file.read())
        if (timestamp - last_timestamp < seconds_cooldown) and (
            timestamp - last_timestamp != 0
        ):
            next_valid_request: float = last_timestamp + seconds_cooldown

            global cooldown_error
            error_message: str = f"Retry at this time: {time.ctime(next_valid_request)}"
            cooldown_error += f"\n{error_message}"

            print(f"ERROR: {error_message}")
            return True

        with open(time_cache_path, "w") as file:
            file.write(str(timestamp))
            return False


def get_icons(items: list[Item]) -> None:
    icons_extension: str = ".png"

    print("Downloading item icons...")
    for item in items:
        item_icon: str | Path | None = item.icon
        if not item_icon:
            continue

        icon_address: str = f"https://web.poecdn.com{item_icon}"
        icon_path = Path("icons", f"{item.id_name}{icons_extension}")
        item.icon = icon_path

        if icon_path.exists():
            continue

        try:
            response: req.Response = req.get(icon_address, timeout=15)
            response.raise_for_status()

            icon_path.write_bytes(response.content)

        except req.HTTPError as error:
            print(f"[ERROR] {error}")


if __name__ == "__main__":
    get_report()
