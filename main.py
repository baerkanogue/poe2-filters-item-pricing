import requests as req
from typing import Any
from dataclasses import dataclass
import json


@dataclass
class Currency:
    name: str
    value: float


def main():
    currency_data: Any = get_currency_data()
    currency_json: Any = currency_data.json()
    with open("log.txt", "w") as file:
        file.write(pretty_json(currency_json))

    divine_exchange_rate: dict[str, float] = {
        "exalted": currency_json["core"]["rates"]["exalted"],
        "chaos": currency_json["core"]["rates"]["chaos"],
    }

    currency_values: dict[str, float] = {}

    for data in currency_json["lines"]:
        currency_values[str(data["id"])] = convert_div_value(
            float(data["primaryValue"]),
            "exalted",
            divine_exchange_rate,
        )

    currency_values = dict(
        sorted(currency_values.items(), key=lambda item: item[1], reverse=True)
    )

    print(currency_values)


def convert_div_value(
    value: float, new_type: str, exchange_rate: dict[str, float]
) -> float:
    return value * exchange_rate[new_type]


def get_currency_data() -> Any:
    league_id: str = get_league_id()
    currency_address: str = (
        f"https://poe.ninja/poe2/api/economy/exchange/current/overview?league={league_id}&type=Currency"
    )

    print("Fetching currency info...")
    try:
        currency_data: req.Response = req.get(currency_address, timeout=15)
        currency_data.raise_for_status()
    except req.HTTPError as error:
        raise error

    return currency_data


def get_league_id() -> str:
    leagues_info_address: str = "https://poe.ninja/poe2/api/economy/leagues"

    print("Fetching current league info...")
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
