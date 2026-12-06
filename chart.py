import data
import matplotlib


def main():
    items: list[data.Item] | None = data.get_items_priced()
    if not items:
        return


if __name__ == "__main__":
    main()
