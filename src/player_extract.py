
import json
import time
import requests
from pathlib import Path

from src.extract import extract_matches, settings


# Find the project folder
project_folder = Path(__file__).resolve().parent.parent

# API address and raw data folder
api_url = "https://api.bigballsdata.com"
raw_folder = project_folder / "data" / "raw"


def extract_player_scorecards(matches):
    """
    Fetch and save the scorecard for each match.
    """

    # Use the shared API key settings
    api_key = settings.BBS_API_KEY

    headers = {
        "Authorization": f"Bearer {api_key}"
    }

    all_scorecards = []

    # Request scorecard for each match
    for match in matches:

        match_id = match["id"]

        url = f"{api_url}/v1/cricket/matches/{match_id}/scorecard"

        # Try each scorecard request maximum 3 times
        for attempt in range(3):

            try:
                response = requests.get(
                    url,
                    headers=headers,
                    timeout=30
                )

            # Internet problem or slow API: wait and try again
            except (requests.Timeout, requests.ConnectionError):

                if attempt < 2:
                    print("Connection problem. Retrying...")
                    time.sleep(2)
                    continue

                raise

            # Retry temporary errors
            if response.status_code in [429, 500, 502, 503, 504]:

                if attempt < 2:
                    print(f"Request failed for {match_id}. Retrying...")
                    time.sleep(2)
                    continue

            response.raise_for_status()
            break

        result = response.json()

        # Get scorecard data
        scorecard = result.get("data")

        if not scorecard:
            print(f"No scorecard data returned for match: {match_id}")
            continue

        # Keep the match ID with the scorecard
        all_scorecards.append(scorecard)

        print(f"Scorecard extracted: {match_id}")

    # Create raw folder if needed
    raw_folder.mkdir(parents=True, exist_ok=True)

    # Save raw scorecard data
    file_path = raw_folder / "player_scorecards.json"

    with open(file_path, "w", encoding="utf-8") as file:
        json.dump(all_scorecards, file, indent=4)

    print(f"\nScorecards extracted: {len(all_scorecards)}")
    print(f"Raw scorecards saved to: {file_path}")

    return all_scorecards


if __name__ == "__main__":

    # Extract matches
    matches = extract_matches()

    # Extract their player scorecards
    if matches:
        extract_player_scorecards(matches)
    else:
        print("No matches available for scorecard extraction.")

