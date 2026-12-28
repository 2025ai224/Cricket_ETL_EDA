
from pathlib import Path

import pandas as pd


# Find the main project folder
project_folder = Path(__file__).resolve().parent.parent

# Choose where processed data will be saved
processed_folder = project_folder / "data" / "processed"


def load_matches(validated_matches):
    """
    Save validated match records to CSV.
    """

    processed_folder.mkdir(parents=True, exist_ok=True)

    # Convert records into a DataFrame
    matches_df = pd.DataFrame(validated_matches).convert_dtypes()

    # Remove duplicate matches
    matches_df = matches_df.drop_duplicates(
        subset="match_id"
    )

    # Save matches to CSV
    csv_path = processed_folder / "matches.csv"

    matches_df.to_csv(
        csv_path,
        index=False
    )

    print(f"Matches saved to CSV: {csv_path}")
    print(f"Total matches loaded: {len(matches_df)}")


def load_player_performance(batting_records, bowling_records):
    """
    Save validated batting and bowling records to CSV.
    """

    processed_folder.mkdir(parents=True, exist_ok=True)

    # Convert records into DataFrames
    batting_df = pd.DataFrame(batting_records)
    bowling_df = pd.DataFrame(bowling_records)

    print(f"Batting rows before removing duplicates: {len(batting_df)}")
    print(f"Bowling rows before removing duplicates: {len(bowling_df)}")

    # Remove duplicate batting records
    batting_df = batting_df.drop_duplicates(
        subset=["match_id", "innings_number", "player_id"]
    )

    # Remove duplicate bowling records
    bowling_df = bowling_df.drop_duplicates(
        subset=["match_id", "innings_number", "player_id"]
    )

    # Save batting data to CSV
    batting_df.to_csv(
        processed_folder / "batting.csv",
        index=False
    )

    # Save bowling data to CSV
    bowling_df.to_csv(
        processed_folder / "bowling.csv",
        index=False
    )

    print(f"Batting records loaded: {len(batting_df)}")
    print(f"Bowling records loaded: {len(bowling_df)}")


