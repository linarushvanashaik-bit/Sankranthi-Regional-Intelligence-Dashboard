
import json
from pathlib import Path


# Find the project folder
BASE_DIR = Path(__file__).resolve().parent

CONFIG_FILE = BASE_DIR / "config.json"
REGIONS_FILE = BASE_DIR / "regions.json"


def load_json(file_path):
    """Load and return data from a JSON file."""

    with open(file_path, "r", encoding="utf-8") as file:
        return json.load(file)


def validate_regions(config, region_data):
    """Check whether regional configuration is valid."""

    expected_states = {
        state["code"]: state["name"]
        for state in config["states"]
    }

    seen_states = set()
    total_regions = 0

    for state_data in region_data["regions"]:

        state_code = state_data["state_code"]
        state_name = state_data["state"]

        if state_code not in expected_states:
            raise ValueError(
                f"Unknown state code: {state_code}"
            )

        if expected_states[state_code] != state_name:
            raise ValueError(
                f"State name mismatch: {state_name}"
            )

        if state_code in seen_states:
            raise ValueError(
                f"Duplicate state: {state_name}"
            )

        seen_states.add(state_code)

        candidates = state_data["candidates"]

        if not candidates:
            raise ValueError(
                f"No regions found for {state_name}"
            )

        region_names = set()

        for region in candidates:

            name = region["name"].strip()
            focus = region["focus"]

            if not name:
                raise ValueError("Region name cannot be empty")

            if name.lower() in region_names:
                raise ValueError(
                    f"Duplicate region: {name}"
                )

            if not focus:
                raise ValueError(
                    f"Missing sector focus for {name}"
                )

            region_names.add(name.lower())
            total_regions += 1

    missing_states = set(expected_states) - seen_states

    if missing_states:
        raise ValueError(
            f"Missing states: {missing_states}"
        )

    return total_regions


def display_regions(region_data):
    """Display candidate regions state by state."""

    print("\n" + "=" * 55)
    print("       SANKRANTHI REGIONAL INTELLIGENCE")
    print("=" * 55)

    for state_data in region_data["regions"]:

        print(f"\nSTATE: {state_data['state']}")

        for region in state_data["candidates"]:

            sectors = ", ".join(region["focus"])

            print(f"  Region : {region['name']}")
            print(f"  Sectors: {sectors}")
            print("  " + "-" * 40)


def main():

    print("\nStarting Regional Intelligence Engine...")

    try:
        config = load_json(CONFIG_FILE)
        region_data = load_json(REGIONS_FILE)

        total_regions = validate_regions(
            config,
            region_data
        )

        display_regions(region_data)

        print("\n" + "=" * 55)
        print("REGIONAL CONFIGURATION VALIDATION")
        print("=" * 55)

        print("States validated :", len(config["states"]))
        print("Regions identified:", total_regions)
        print("Validation status: SUCCESS")

    except FileNotFoundError as error:
        print(f"File not found: {error}")

    except json.JSONDecodeError as error:
        print(f"Invalid JSON: {error}")

    except (KeyError, TypeError, ValueError) as error:
        print(f"Configuration error: {error}")


if __name__ == "__main__":
    main()
