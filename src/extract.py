import json
import time
import requests
from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict


# Find the main project folder
project_folder = Path(__file__).resolve().parent.parent


# Load API key using Pydantic Settings
class Settings(BaseSettings):
    BBS_API_KEY: str

    model_config = SettingsConfigDict(
        env_file=project_folder / ".env",
        env_file_encoding="utf-8"
    )


settings = Settings()


# API address and raw data folder
api_url = "https://api.bigballsdata.com/v1/matches"
raw_folder = project_folder / "data" / "raw"


def extract_matches():

    # Get the API key
    api_key = settings.BBS_API_KEY

    # Prepare API authentication
    headers = {
        "Authorization": f"Bearer {api_key}"
    }

    all_matches = []
    page = 1

    while True:

        parameters = {
            "sport": "cricket",
            "league": "psl",
            "status": "finished",
            "limit": 200,
            "page": page
        }

        # Try the API request maximum 3 times
        for attempt in range(3):

            try:
                response = requests.get(
                    api_url,
                    headers=headers,
                    params=parameters,
                    timeout=30
                )

            # Internet problem or slow API: wait and try again
            except (requests.Timeout, requests.ConnectionError):

                if attempt < 2:
                    print("Connection problem. Retrying...")
                    time.sleep(2)
                    continue

                raise

            # Retry temporary server errors
            if response.status_code in [429, 500, 502, 503, 504]:

                if attempt < 2:
                    print("API request failed. Retrying...")
                    time.sleep(2)
                    continue

            # Raise error if request failed
            response.raise_for_status()
            break

        # Convert response into Python data
        data = response.json()
        matches = data.get("data", [])

        if not matches:
            break

        all_matches.extend(matches)

        print(f"Page {page}: {len(matches)} matches extracted")

        if len(matches) < 200:
            break

        page += 1

    # Create raw data folder if needed
    raw_folder.mkdir(parents=True, exist_ok=True)

    # Save raw match data
    file_path = raw_folder / "matches.json"

    with open(file_path, "w", encoding="utf-8") as file:
        json.dump(all_matches, file, indent=4)

    print(f"Number of matches extracted: {len(all_matches)}")
    print(f"Raw data saved to: {file_path}")

    return all_matches


# Run when this file is executed directly
if __name__ == "__main__":

    matches = extract_matches()

    if matches:
        first_match = matches[0]

        print("\nFirst match:")
        print(first_match["home"]["name"], "vs", first_match["away"]["name"])
