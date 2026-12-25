import base64
import inspect
import json
import re
from pathlib import Path
from textwrap import dedent

import pandas as pd
import streamlit as st
from pydantic import ValidationError

from transform import transform_matches
from validate import BattingPerformance, BowlingPerformance, CricketMatch
from viva_choices import show_choices
from viva_class import show_class_questions


PROJECT_FOLDER = Path(__file__).resolve().parent.parent
RAW_FOLDER = PROJECT_FOLDER / "data" / "raw"
CSV_FOLDER = PROJECT_FOLDER / "data" / "processed"


def show_code(file_name, first_line, last_line):
    """Show a part of a real project file, from first_line to last_line."""

    lines = (PROJECT_FOLDER / file_name).read_text(encoding="utf-8").splitlines()

    start = next(i for i, line in enumerate(lines) if first_line in line)
    end = next(i for i in range(start, len(lines)) if last_line in lines[i])

    st.caption(f"{file_name}, line {start + 1} to {end + 1}")
    st.code(
        dedent("\n".join(lines[start:end + 1])),
        language="python", wrap_lines=True
    )


def find(file_name, pattern):
    """Read one value from a project file, so nothing is typed by hand here."""

    text = (PROJECT_FOLDER / file_name).read_text(encoding="utf-8")
    return re.search(pattern, text).group(1)


def show_table(rows):
    st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch")


@st.cache_data
def load_raw_matches():
    with open(RAW_FOLDER / "matches.json", "r", encoding="utf-8") as file:
        return json.load(file)


# ---------- 1. Extract ----------

def show_extract():

    st.subheader("The API request")
    st.code("GET " + find("src/extract.py", r'api_url = "(.+)"'), language=None)

    left, right = st.columns(2, gap="large")

    with left:
        st.write("Query parameters, read from src/extract.py")

        meanings = {
            "sport": "Only cricket",
            "league": "Only the PSL",
            "status": "Only completed matches",
            "limit": "Matches on one page",
            "page": "Which page to get, starts at 1"
        }
        show_table([
            {
                "Parameter": name,
                "Value": find("src/extract.py", rf'"{name}": "?(\w+)"?').strip(),
                "What it does": meaning
            }
            for name, meaning in meanings.items()
        ])

    with right:
        st.write("Status codes")
        show_table({
            "Code": ["200", "401", "429", "500 to 504"],
            "Meaning": ["Success", "Wrong API key", "Too many requests", "Server problem"],
            "What the code does": [
                "Reads the JSON", "Stops with an error",
                "Waits, tries again (3 times)", "Waits, tries again (3 times)"
            ]
        })

    left, right = st.columns(2, gap="large")

    with left:
        st.subheader("The key comes from .env")
        show_code("src/extract.py", "class Settings", "settings = Settings()")

    with right:
        st.subheader("Errors and retries")
        show_code("src/extract.py", "for attempt in range(3)", "            break")

    st.subheader("Run it live")
    st.code("python -m src.extract", language="bash")


# ---------- 2. Transform ----------

def show_transform():

    raw_matches = load_raw_matches()
    clean_matches = pd.DataFrame(transform_matches(raw_matches))

    col1, col2, col3 = st.columns(3)
    col1.metric("Rows before cleaning", len(raw_matches), border=True)
    col2.metric("Rows after cleaning", len(clean_matches), border=True)
    col3.metric("Rows dropped", len(raw_matches) - len(clean_matches), border=True)

    st.subheader("One match, before and after")
    number = st.slider("Match number", 1, len(raw_matches), 1)
    raw = raw_matches[number - 1]

    left, right = st.columns(2, gap="large")
    with left:
        st.write("From the API: nested")
        st.json({key: raw.get(key) for key in
                 ["id", "home", "away", "kickoff_utc", "linescore"]}, expanded=2)
    with right:
        st.write("After transform: one flat row")
        row = clean_matches[clean_matches["match_id"] == raw["id"]].iloc[0]
        show_table({"Column": row.index, "Value": row.astype(str).values})

    st.subheader("Cleaning steps in pandas")
    show_code("src/transform.py", "# Clean the records with Pandas", 'return matches_df.to_dict("records")')

    st.subheader("Missing values and types in the saved data")
    name = st.selectbox("File", ["matches.csv", "batting.csv", "bowling.csv"])
    table = pd.read_csv(CSV_FOLDER / name)
    show_table({
        "Column": table.columns,
        "Type": table.dtypes.astype(str).values,
        "Missing values": table.isna().sum().values
    })


# ---------- 3. Validate ----------

def show_validate():

    st.subheader("Try to break the model")
    st.write("Change a value, for example 15 wickets, and see what Pydantic says.")

    col1, col2, col3, col4 = st.columns(4)

    record = {
        "match_id": "match-1",
        "innings_number": 1,
        "player_id": "player-1",
        "player_name": col1.text_input("Bowler name", "Shaheen Shah Afridi"),
        "overs": "4.0",
        "maidens": 0,
        "runs": col2.number_input("Runs conceded", -50, 200, 25),
        "wickets": col3.number_input("Wickets", -5, 20, 2),
        "economy": 6.25,
        "wides": col4.number_input("Wides", -5, 50, 1),
        "no_balls": 0
    }

    try:
        BowlingPerformance.model_validate(record)
        st.success("Accepted. This record would be saved.")

    except ValidationError as error:
        st.error("Rejected. This record is skipped and the pipeline keeps running.")
        show_table([
            {
                "Field": problem["loc"][0],
                "Value": str(problem["input"]),
                "Rule it broke": problem["type"],
                "Message": problem["msg"]
            }
            for problem in error.errors()
        ])

    st.subheader("The models")
    models = {
        "Bowling": BowlingPerformance,
        "Batting": BattingPerformance,
        "Match": CricketMatch
    }
    choice = st.radio("Model", list(models), horizontal=True)
    st.caption("src/validate.py")
    st.code(inspect.getsource(models[choice]), language="python")

    st.subheader("Bad records are skipped, not saved")
    show_code("src/validate.py", "def validate_bowling_records", "return validated_records")

    st.write("Show it in the terminal")
    st.code("python -m src.show_rejected", language="bash")


# ---------- 4. Load ----------

def show_load():

    st.subheader("Reload a saved file")
    name = st.selectbox("CSV file", ["matches.csv", "batting.csv", "bowling.csv"])
    table = pd.read_csv(CSV_FOLDER / name)

    st.code(f'df = pd.read_csv("data/processed/{name}")\ndf.shape   # {table.shape}',
            language="python")
    st.dataframe(table.head(5), hide_index=True, width="stretch")

    st.subheader("A second run adds no duplicates")
    keys = ["match_id"] if name == "matches.csv" else ["match_id", "innings_number", "player_id"]

    twice = pd.concat([table, table])
    cleaned = twice.drop_duplicates(subset=keys)

    col1, col2, col3 = st.columns(3)
    col1.metric("Rows in the file", f"{len(table):,}", border=True)
    col2.metric("Same data added twice", f"{len(twice):,}", border=True)
    col3.metric("After drop_duplicates", f"{len(cleaned):,}", border=True)

    st.caption("Keys that must be unique: " + ", ".join(keys))

    st.subheader("What index=False changes")
    small = table.iloc[:3, 1:5]

    left, right = st.columns(2, gap="large")
    with left:
        st.write("index=False, used in this project")
        st.code(small.to_csv(index=False), language=None)
    with right:
        st.write("Without it, an extra column appears")
        st.code(small.to_csv(), language=None)

    st.subheader("The code")
    show_code("src/load.py", "def load_matches", "index=False")


# ---------- 5. EDA ----------

@st.cache_data
def load_notebook():
    path = PROJECT_FOLDER / "notebooks" / "cricket_eda.ipynb"
    with open(path, "r", encoding="utf-8") as file:
        return json.load(file)["cells"]


def show_output(output):
    """Show one saved notebook output: a graph, a table or printed text."""

    data = output.get("data", {})

    if "image/png" in data:
        st.image(base64.b64decode(data["image/png"]))
    elif "text/html" in data:
        st.html("".join(data["text/html"]))
    else:
        text = output.get("text") or data.get("text/plain") or []
        st.code("".join(text), language=None)


def show_eda():

    st.write("Everything here is read from notebooks/cricket_eda.ipynb: "
             "the same text, code, tables and graphs.")

    # A new section starts at every "## " heading
    sections = {}
    title = None

    for cell in load_notebook():
        source = "".join(cell["source"])

        if cell["cell_type"] == "markdown" and source.startswith("## "):
            title = source.splitlines()[0].replace("## ", "")
            sections[title] = []

        if title:
            sections[title].append((cell, source))

    names = list(sections)
    choice = st.selectbox("Section", names, index=len(names) - 1)
    show_all_code = st.toggle("Show the code", value=True)

    for cell, source in sections[choice]:
        if cell["cell_type"] == "markdown":
            st.markdown(source)
        else:
            if show_all_code:
                st.code(source, language="python")
            for output in cell["outputs"]:
                show_output(output)


# ---------- 6. Questions ----------

def show_questions():

    raw_count = len(load_raw_matches())
    matches = pd.read_csv(CSV_FOLDER / "matches.csv")
    batting = pd.read_csv(CSV_FOLDER / "batting.csv")
    bowling = pd.read_csv(CSV_FOLDER / "bowling.csv")

    no_winner = matches["winner"].isna().sum()
    not_out = batting["dismissal_type"].isna().sum()

    names = bowling.groupby("player_name")["player_id"].nunique()
    shared_names = (names > 1).sum()

    limit = int(find("src/extract.py", r'"limit": (\d+)'))
    tries = find("src/extract.py", r"for attempt in range\((\d+)\)")
    wait = find("src/extract.py", r"time\.sleep\((\d+)\)")
    timeout = find("src/extract.py", r"timeout=(\d+)")
    endpoint = find("src/extract.py", r'api_url = "(.+)"')
    pages = -(-raw_count // limit)

    # Break one rule on purpose, to show the real error message
    bad_record = {**bowling.iloc[0].to_dict(), "wickets": 15}
    bad_record["overs"] = str(bad_record["overs"])

    try:
        BowlingPerformance.model_validate(bad_record)
        problem = {"loc": ["none"], "msg": "accepted"}
    except ValidationError as error:
        problem = error.errors()[0]

    groups = {
        "Extract": [
            ("Which endpoint did you call, and what does each parameter do?",
             f"`{endpoint}` gives the matches. `sport` and `league` pick PSL cricket, `status` keeps "
             f"finished matches, `limit` asks for {limit} per page and `page` picks the page. "
             "A second endpoint, `/v1/cricket/matches/{match_id}/scorecard`, gives each scorecard."),
            ("Why is there a loop over pages?",
             f"One page holds {limit} matches and there are {raw_count}, so {pages} pages are needed. "
             "The loop stops when a page has fewer matches than the limit."),
            ("What happens if the API returns 429 or 500?",
             f"The code waits {wait} seconds and tries again, {tries} tries in total. After the last try, "
             "`raise_for_status()` stops the program with an error."),
            ("Why is a 401 not tried again?",
             "401 means the key is wrong. Trying again would send the same wrong key."),
            ("Why is there a timeout?",
             f"Without it, a slow server could make the program wait forever. After {timeout} seconds "
             "the request stops and is tried again."),
            ("Where is the API key, and why not in the code?",
             "In `.env`, which is listed in `.gitignore`. The repo is public, so a key in the code could be "
             "used by anyone. `BaseSettings` reads it and gives a clear error if it is missing."),
        ],
        "Transform": [
            ("How many rows came in, how many were dropped, and why?",
             f"{raw_count} matches came in and {len(matches)} were saved, so {raw_count - len(matches)} were "
             f"dropped. Batting has {len(batting):,} rows and bowling has {len(bowling):,}. "
             "The API data had no duplicates and no invalid values."),
            ("How did you handle missing values?",
             f"They were kept, because they mean something. {no_winner} matches have no winner because they were "
             f"abandoned, and {not_out:,} empty dismissals mean the batter was not out. "
             "Filling them would invent data."),
            ("How is the winner decided?",
             "The API gives innings scores, so `find_winner` compares the main innings. If they are equal, "
             "the super over decides."),
            ("Why change NaN to None?",
             "pandas writes empty values as NaN, but Pydantic accepts None for optional fields."),
        ],
        "Validate": [
            ("Show a rejected record. Which rule failed?",
             f"A real bowling record was changed to 15 wickets. Field `{problem['loc'][0]}`: "
             f"{problem['msg'].lower()}. Try your own values in the Validate tab."),
            ("Why were no real records rejected?",
             "All records from the API follow the rules. The check is there for the day they do not."),
            ("Does one bad record stop the pipeline?",
             "No. `try` and `except ValidationError` are inside the loop, so only that record is skipped."),
            ("What do ge, le and min_length mean?",
             "`ge=0` means 0 or more, `le=10` means 10 or less, and `min_length=1` means the text cannot be empty."),
        ],
        "Load": [
            ("What happens if the pipeline runs twice?",
             "`to_csv` writes the file again from the start, it does not add to the end. "
             "`drop_duplicates` also removes repeated IDs, so the row count stays the same."),
            ("Why index=False?",
             "Otherwise pandas saves its row numbers as an extra column with no name."),
            ("Why keep the raw JSON too?",
             "The cleaning can be repeated without calling the API again."),
        ],
        "EDA": [
            ("Which finding surprised you, and which plot shows it?",
             "Open the EDA tab, section Key findings. The graphs are in the sections above it."),
            ("Why group by player_id and not by name?",
             f"{shared_names} bowler names belong to more than one player. Grouping by name would mix them."),
            ("Why use a minimum number of balls?",
             "A batter who hit one six from one ball has a strike rate of 600. A minimum makes the ranking fair."),
            ("What does 3.4 overs mean?",
             "3 overs and 4 balls, so 22 balls. It is not a normal decimal number."),
        ],
    }

    for group, questions in groups.items():
        st.subheader(group)
        for question, answer in questions:
            with st.expander(question):
                st.markdown(answer)


def show_viva_page():

    tabs = st.tabs([
        "1. Extract", "2. Transform", "3. Validate",
        "4. Load to CSV", "5. EDA", "Class questions", "What, why, why not", "Questions"
    ])
    pages = [show_extract, show_transform, show_validate, show_load, show_eda, show_class_questions, show_choices, show_questions]

    for tab, page in zip(tabs, pages):
        with tab:
            page()
