
from pydantic import BaseModel, ConfigDict, Field, ValidationError


class CricketMatch(BaseModel):

    model_config = ConfigDict(extra="ignore")

    match_id: str = Field(min_length=1)
    league: str | None = None
    match_date: str | None = None
    status: str | None = None

    home_team: str = Field(min_length=1)
    away_team: str = Field(min_length=1)

    home_score: int | None = Field(default=None, ge=0)
    away_score: int | None = Field(default=None, ge=0)

    winner: str | None = None


class BattingPerformance(BaseModel):

    model_config = ConfigDict(extra="ignore")

    match_id: str = Field(min_length=1)
    innings_number: int = Field(ge=1)
    player_id: str = Field(min_length=1)
    player_name: str = Field(min_length=1)

    runs: int = Field(ge=0)
    balls: int = Field(ge=0)
    fours: int = Field(ge=0)
    sixes: int = Field(ge=0)

    strike_rate: float = Field(ge=0)

    dismissal_type: str | None = None
    dismissal_bowler_id: str | None = None


class BowlingPerformance(BaseModel):

    model_config = ConfigDict(extra="ignore")

    match_id: str = Field(min_length=1)
    innings_number: int = Field(ge=1)
    player_id: str = Field(min_length=1)
    player_name: str = Field(min_length=1)

    overs: str = Field(min_length=1)
    maidens: int = Field(ge=0)
    runs: int = Field(ge=0)
    wickets: int = Field(ge=0, le=10)
    economy: float = Field(ge=0)
    wides: int = Field(ge=0)
    no_balls: int = Field(ge=0)


def validate_matches(matches):
    """
    Validate match records and skip invalid records.
    """

    validated_matches = []

    for match in matches:

        try:
            valid_match = CricketMatch.model_validate(match)

            validated_matches.append(valid_match.model_dump())

        except ValidationError as error:
            print("Rejected match:", error)

    print(f"Valid matches: {len(validated_matches)}")
    print(f"Rejected matches: {len(matches) - len(validated_matches)}")

    return validated_matches


def validate_batting_records(records):
    """
    Validate batting records and skip invalid records.
    """

    validated_records = []

    for record in records:

        try:
            player = BattingPerformance.model_validate(record)

            validated_records.append(player.model_dump())

        except ValidationError as error:
            print("Rejected batting record:", error)

    print(f"Valid batting records: {len(validated_records)}")
    print(f"Rejected batting records: {len(records) - len(validated_records)}")

    return validated_records


def validate_bowling_records(records):
    """
    Validate bowling records and skip invalid records.
    """

    validated_records = []

    for record in records:

        try:
            player = BowlingPerformance.model_validate(record)

            validated_records.append(player.model_dump())

        except ValidationError as error:
            print("Rejected bowling record:", error)

    print(f"Valid bowling records: {len(validated_records)}")
    print(f"Rejected bowling records: {len(records) - len(validated_records)}")

    return validated_records
