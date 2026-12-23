from src.validate import validate_bowling_records


# A correct bowling record
good_record = {
    "match_id": "match-1",
    "innings_number": 1,
    "player_id": "player-1",
    "player_name": "Good Bowler",
    "overs": "4.0",
    "maidens": 0,
    "runs": 25,
    "wickets": 2,
    "economy": 6.25,
    "wides": 1,
    "no_balls": 0
}

# Copies of the same record, each with one mistake
negative_runs = {**good_record, "runs": -5}
too_many_wickets = {**good_record, "wickets": 15}
no_name = {**good_record, "player_name": ""}


if __name__ == "__main__":

    print("4 records sent: 1 correct and 3 wrong\n")

    valid_records = validate_bowling_records([
        good_record,
        negative_runs,
        too_many_wickets,
        no_name
    ])

    print("\nRecord that was kept:", valid_records[0]["player_name"])
