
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

            response = requests.get(
                api_url,
                headers=headers,
                params=parameters,
                timeout=30
            )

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













# import json
# import time
# import requests

# from pathlib import Path
# from pydantic import ValidationError
# from pydantic_settings import BaseSettings, SettingsConfigDict


# # Find the main project folder
# project_folder = Path(__file__).resolve().parent.parent


# # Load API key using Pydantic Settings
# class Settings(BaseSettings):

#     BBS_API_KEY: str

#     model_config = SettingsConfigDict(
#         env_file=project_folder / ".env",
#         env_file_encoding="utf-8"
#     )


# # Handle missing API key or configuration
# try:
#     settings = Settings()

# except ValidationError as error:

#     env_file = project_folder / ".env"

#     if not env_file.exists():
#         raise RuntimeError(
#             ".env file not found and BBS_API_KEY is not available. "
#             "Create a .env file and add your API key."
#         ) from error

#     raise RuntimeError(
#         "BBS_API_KEY is missing from the .env file. "
#         "Please add your API key."
#     ) from error


# # API address and raw data folder
# api_url = "https://api.bigballsdata.com/v1/matches"
# raw_folder = project_folder / "data" / "raw"


# def make_api_request(url, headers, parameters=None):

#     # Temporary errors for which we will retry
#     retryable_status_codes = [429, 500, 502, 503, 504]

#     # Try the request maximum 3 times
#     for attempt in range(3):

#         try:

#             response = requests.get(
#                 url,
#                 headers=headers,
#                 params=parameters,
#                 timeout=30
#             )

#         except requests.exceptions.Timeout as error:

#             if attempt < 2:
#                 print("Request timed out. Retrying...")
#                 time.sleep(2)
#                 continue

#             raise RuntimeError(
#                 "API request failed: Request timed out after 3 attempts."
#             ) from error

#         except requests.exceptions.ConnectionError as error:

#             if attempt < 2:
#                 print("Connection failed. Retrying...")
#                 time.sleep(2)
#                 continue

#             raise RuntimeError(
#                 "API request failed: Could not connect to the server."
#             ) from error

#         except requests.exceptions.RequestException as error:

#             raise RuntimeError(
#                 f"API request failed: {error}"
#             ) from error

#         # Retry temporary HTTP errors
#         if response.status_code in retryable_status_codes:

#             if attempt < 2:
#                 print(
#                     f"Temporary API error: {response.status_code}. "
#                     "Retrying..."
#                 )
#                 time.sleep(2)
#                 continue

#         # Handle all unsuccessful HTTP responses
#         try:
#             response.raise_for_status()

#         except requests.exceptions.HTTPError as error:

#             status_code = response.status_code

#             if status_code == 400:
#                 message = "Bad request. Check the API parameters."

#             elif status_code == 401:
#                 message = "Unauthorized. Check your API key."

#             elif status_code == 403:
#                 message = "Access forbidden. Check your API permissions."

#             elif status_code == 404:
#                 message = "API endpoint or resource not found."

#             elif status_code == 429:
#                 message = "API rate limit exceeded."

#             elif status_code >= 500:
#                 message = f"Server error: HTTP {status_code}."

#             else:
#                 message = f"Unexpected HTTP error: {status_code}."

#             raise RuntimeError(message) from error

#         return response

#     raise RuntimeError("API request failed after 3 attempts.")


# def extract_matches():

#     # Get the API key
#     api_key = settings.BBS_API_KEY

#     # Prepare API authentication
#     headers = {
#         "Authorization": f"Bearer {api_key}"
#     }

#     all_matches = []
#     page = 1

#     while True:

#         parameters = {
#             "sport": "cricket",
#             "league": "psl",
#             "status": "finished",
#             "limit": 200,
#             "page": page
#         }

#         # Send API request with error handling
#         response = make_api_request(
#             api_url,
#             headers,
#             parameters
#         )

#         # Convert response into Python data
#         try:
#             data = response.json()

#         except ValueError as error:
#             raise RuntimeError(
#                 "API returned an invalid JSON response."
#             ) from error

#         if not isinstance(data, dict):
#             raise RuntimeError(
#                 "Unexpected API response format."
#             )

#         # Check whether the API response contains match data
#         if "data" not in data:
#             raise RuntimeError(
#                 "API response is missing the 'data' field."
#             )

#         matches = data["data"]

#         if not isinstance(matches, list):
#             raise RuntimeError(
#                 "The API response does not contain a valid matches list."
#             )

#         if not matches:
#             break

#         all_matches.extend(matches)

#         print(f"Page {page}: {len(matches)} matches extracted")

#         if len(matches) < 200:
#             break

#         page += 1

#     # Create raw data folder if needed
#     raw_folder.mkdir(parents=True, exist_ok=True)

#     # Save raw match data
#     file_path = raw_folder / "matches.json"

#     with open(file_path, "w", encoding="utf-8") as file:
#         json.dump(all_matches, file, indent=4)

#     print(f"Number of matches extracted: {len(all_matches)}")
#     print(f"Raw data saved to: {file_path}")

#     return all_matches


# # Run when this file is executed directly
# if __name__ == "__main__":

#     try:
#         matches = extract_matches()

#         if matches:
#             first_match = matches[0]

#             print("\nFirst match:")
#             print(
#                 first_match["home"]["name"],
#                 "vs",
#                 first_match["away"]["name"]
#             )

#         else:
#             print("No matches were extracted.")

#     except (RuntimeError, OSError, KeyError) as error:
#         print(f"\nExtraction failed: {error}")
