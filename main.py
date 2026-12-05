import requests as req
from typing import Any
import json


def main():
    league_id: str = get_league_id()
    currency_info_address: str = (
        f"https://poe.ninja/poe2/api/economy/exchange/current/overview?league={league_id}&type=Currency"
    )

    try:
        currency_info: req.Response = req.get(currency_info_address, timeout=15)
        currency_info.raise_for_status()
    except req.HTTPError as error:
        raise error

    with open("log.txt", "w") as file:
        file.write(pretty_json(currency_info.json()))


def get_league_id() -> str:
    leagues_info_address: str = "https://poe.ninja/poe2/api/economy/leagues"

    try:
        leagues_info: req.Response = req.get(leagues_info_address, timeout=15)
        leagues_info.raise_for_status()
    except req.HTTPError as error:
        raise (error)

    current_league_id: str = leagues_info.json()[0]["id"]

    return current_league_id


def pretty_json(json_data: Any) -> str:
    return json.dumps(json_data, indent=2)


if __name__ == "__main__":
    main()
