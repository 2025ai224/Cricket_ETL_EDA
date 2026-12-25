from pathlib import Path

import pandas as pd
import streamlit as st

from viva_choices import get_code



PROCESSED_FOLDER = Path(__file__).resolve().parent.parent / "data" / "processed"


def get_values():
    """Count the rows of the saved CSV files."""

    matches_df = pd.read_csv(PROCESSED_FOLDER / "matches.csv")
    batting_df = pd.read_csv(PROCESSED_FOLDER / "batting.csv")
    bowling_df = pd.read_csv(PROCESSED_FOLDER / "bowling.csv")

    return {
        "matches": len(matches_df),
        "matches_minus_one": len(matches_df) - 1,
        "pages": -(-len(matches_df) // 200),
        "no_winner": int(matches_df["winner"].isna().sum()),
        "match_columns": len(matches_df.columns),
        "batting": f"{len(batting_df):,}",
        "bowling": f"{len(bowling_df):,}"
    }


# Questions that sir gave us in class, with other ways to ask them.
# The names in { } are filled with values from the project files.
CLASS_QUESTIONS = [
    {
        "topic": "Input and output",
        "question": "What is the input of your project?",
        "ask": "Where does everything start?",
        "answer": "JSON data from a cricket API: all finished PSL matches and one scorecard for each match.",
        "file": "src/extract.py",
        "code": "response = requests.get(",
        "lines": 6
    },
    {
        "topic": "Input and output",
        "question": "What is the output, and what does it tell you?",
        "ask": "What do I get when your program is finished?",
        "answer": "Three CSV files: {matches} matches, {batting} batting rows and {bowling} bowling rows. The EDA notebook uses them to answer questions about PSL.",
        "file": "src/load.py",
        "code": "matches_df.to_csv(",
        "lines": 4
    },
    {
        "topic": "Input and output",
        "question": "How many columns does one match have, and why?",
        "ask": "What must you change if I ask for one more column?",
        "answer": "{match_columns} columns, the ones we need for the analysis. For a new one we add a line in `transform.py` and a field in the Pydantic model.",
        "file": "src/transform.py",
        "code": "match_record = {",
        "lines": 12
    },
    {
        "topic": "Model, layers and passes",
        "question": "Where is your model, and does it have layers or neurons?",
        "ask": "What is the hidden layer in this project?",
        "answer": "There is no machine learning model. This is an ETL and EDA project. The word model is only used for Pydantic models, which are rules for one correct record.",
        "file": "src/validate.py",
        "code": "class CricketMatch(BaseModel):",
        "lines": 3
    },
    {
        "topic": "Model, layers and passes",
        "question": "Is there a forward or a backward pass?",
        "ask": "Does your program learn from its mistakes?",
        "answer": "No. Data goes one way: extract, transform, validate, load. Nothing is learned, so there is no backward pass, no gradient and no `torch.no_grad()`.",
        "file": "src/main.py",
        "code": "# Step 2:",
        "lines": 2
    },
    {
        "topic": "Model, layers and passes",
        "question": "Is there an activation function or a loss function?",
        "ask": "Which of your three projects has no loss, and why?",
        "answer": "No. They are parts of a model that learns. This project collects and checks data. BikeWise uses ReLU and MSELoss, and the Fake News project uses Logistic Regression.",
        "file": "src/main.py",
        "code": "# Step 3:",
        "lines": 2
    },
    {
        "topic": "Finding errors",
        "question": "Where do you compare data and find errors?",
        "ask": "Which line finds a wrong record?",
        "answer": "In `validate.py`. Pydantic compares every record with our rules. A wrong one gives a `ValidationError`, is printed and is left out.",
        "file": "src/validate.py",
        "code": "CricketMatch.model_validate(",
        "lines": 1
    },
    {
        "topic": "Finding errors",
        "question": "How do you know that the numbers from the API are correct?",
        "ask": "Did you trust the API or check it?",
        "answer": "In the notebook we calculate strike rate and economy ourselves and compare them with the API values. There was no difference.",
        "file": "notebooks/cricket_eda.ipynb",
        "code": "our_strike_rate =",
        "lines": 2
    },
    {
        "topic": "Finding errors",
        "question": "What happens when the API gives an error?",
        "ask": "What if I switch off the internet now?",
        "answer": "`main.py` still works, because it reads the saved JSON. `extract.py` tries 3 times for temporary problems and then shows the error.",
        "file": "src/extract.py",
        "code": "if response.status_code in",
        "lines": 7
    },
    {
        "topic": "CPU or GPU",
        "question": "Did you use the CPU or the GPU?",
        "ask": "Would a GPU make this project faster?",
        "answer": "The CPU. There is no training. Extraction mostly waits for the internet, and pandas cleans this small data quickly, so a GPU would not help.",
        "file": "src/transform.py",
        "code": "matches_df = pd.DataFrame(transformed_matches)",
        "lines": 2
    },
    {
        "topic": "Connection with the other projects",
        "question": "Which concepts did you use again in Projects 2 and 3?",
        "ask": "What did Project 1 teach you for the others?",
        "answer": "The same steps and names: read raw data, clean, remove duplicates, save to `data/processed`. Also `.env` for keys, `Path` for folders and `raise_for_status()` for downloads.",
        "file": "src/load.py",
        "code": "processed_folder = project_folder",
        "lines": 1
    },
    {
        "topic": "Connection with the other projects",
        "question": "Could you train a model on this data?",
        "ask": "What would be the target if you made a prediction?",
        "answer": "Yes. For example, predict the winner from the teams and the season. It would be classification. We must not use the final scores as inputs, because they give the answer away.",
        "file": "src/transform.py",
        "code": "match_record = {",
        "lines": 12
    },
    {
        "topic": "Extract: size of the data",
        "question": "Why is the limit 200, and how many requests did you need?",
        "ask": "If a league has 1,000 matches, does your code still work?",
        "answer": "200 matches come in one page. For {matches} matches we needed {pages} requests. The loop asks for the next page until a page has fewer than 200 matches, so more matches are no problem.",
        "file": "src/extract.py",
        "code": "\"limit\": 200",
        "lines": 2
    },
    {
        "topic": "Extract: size of the data",
        "question": "What is timeout=30, and why this number?",
        "ask": "What if the API never answers?",
        "answer": "We wait at most 30 seconds for an answer. Without a timeout the program could wait forever. 30 is our choice: long enough for a slow API.",
        "file": "src/extract.py",
        "code": "timeout=30",
        "lines": 1
    },
    {
        "topic": "Extract: size of the data",
        "question": "Why 3 attempts?",
        "ask": "What does your program do when the internet is bad for one second?",
        "answer": "One short problem should not stop the program. But if 3 tries fail, the problem is real, so we show the error. Between the tries it waits 2 seconds.",
        "file": "src/extract.py",
        "code": "for attempt in range(3):",
        "lines": 1
    },
    {
        "topic": "Extract: size of the data",
        "question": "What does the header do in your request?",
        "ask": "How does the API know that it is you?",
        "answer": "It carries our API key as `Bearer <key>`. Without a correct key the API refuses the request, for example with status 401.",
        "file": "src/extract.py",
        "code": "headers = {",
        "lines": 3
    },
    {
        "topic": "Extract: size of the data",
        "question": "Why is the data saved as JSON first?",
        "ask": "Why not write the CSV directly?",
        "answer": "The raw answer has data inside data, and JSON can keep this shape. If our cleaning has a mistake, we correct it and run it again without the API.",
        "file": "src/extract.py",
        "code": "json.dump(",
        "lines": 1
    },
    {
        "topic": "Extract: size of the data",
        "question": "Why does the scorecard need its own request?",
        "ask": "Why does one of your files take much longer?",
        "answer": "The match list has no player data. So we ask for one scorecard per match: {matches} requests.",
        "file": "src/player_extract.py",
        "code": "for match in matches:",
        "lines": 2
    },
    {
        "topic": "Transform: shape of the data",
        "question": "What is the shape of your data before and after transform?",
        "ask": "Can I open the API answer in Excel?",
        "answer": "Before: dictionaries and lists inside each other. After: a flat table, one row for each match and {match_columns} columns.",
        "file": "src/transform.py",
        "code": "matches_df = pd.DataFrame(transformed_matches)",
        "lines": 1
    },
    {
        "topic": "Transform: shape of the data",
        "question": "What is one row in each of your files?",
        "ask": "If I see one player twice, is it an error?",
        "answer": "matches.csv: one match. batting.csv and bowling.csv: one player in one innings. A player plays many matches, so he appears many times.",
        "file": "src/player_transform.py",
        "code": "for innings in scorecard",
        "lines": 2
    },
    {
        "topic": "Transform: shape of the data",
        "question": "How does your code decide the winner?",
        "ask": "Two teams have the same runs. What does your code say?",
        "answer": "More runs in the main innings wins. If they are equal, the super over decides. If this is also equal, it is a tie.",
        "file": "src/transform.py",
        "code": "if home_innings[0] > away_innings[0]:",
        "lines": 5
    },
    {
        "topic": "Transform: shape of the data",
        "question": "Why is an empty score None and not 0?",
        "ask": "A match was stopped by rain. What will I see in your file?",
        "answer": "The team did not bat, so there is no score. 0 would mean that it batted and made no runs, and the average would be wrong. The winner is empty too: {no_winner} matches.",
        "file": "src/transform.py",
        "code": "home_score = home_innings[0] if home_innings else None",
        "lines": 2
    },
    {
        "topic": "Transform: shape of the data",
        "question": "What is the purpose of `or {{}}`?",
        "ask": "What if the API sends null for the home team?",
        "answer": "It uses an empty dictionary in place of `None`. Then the next `.get()` works and gives `None`, and the program does not crash.",
        "file": "src/transform.py",
        "code": "home = match.get(\"home\") or {}",
        "lines": 2
    },
    {
        "topic": "Transform: shape of the data",
        "question": "What happens if you remove drop_duplicates?",
        "ask": "The API sends one match twice. Will your totals change?",
        "answer": "Without this line the match would count twice in every total. With it, only the first row for each `match_id` stays.",
        "file": "src/transform.py",
        "code": "matches_df = matches_df.drop_duplicates(subset=\"match_id\")",
        "lines": 1
    },
    {
        "topic": "Transform: shape of the data",
        "question": "Why do you sort the data?",
        "ask": "Will your file look the same tomorrow?",
        "answer": "So the oldest match is first and every run gives the same order. `match_id` decides when two dates are equal.",
        "file": "src/transform.py",
        "code": "matches_df = matches_df.sort_values(",
        "lines": 1
    },
    {
        "topic": "Validate: rules and limits",
        "question": "Which limits did you set, and why?",
        "ask": "A bowler took 11 wickets. What does your program say?",
        "answer": "Runs and balls cannot be below 0. Wickets are from 0 to 10, because a team has only 10 wickets. The record with 11 is rejected.",
        "file": "src/validate.py",
        "code": "wickets: int",
        "lines": 1
    },
    {
        "topic": "Validate: rules and limits",
        "question": "What is the job of one Pydantic model?",
        "ask": "Which part of your code acts like a gate?",
        "answer": "It describes one correct record: the names, the types and the limits. Only records that follow it go to the CSV file.",
        "file": "src/validate.py",
        "code": "class BowlingPerformance(BaseModel):",
        "lines": 6
    },
    {
        "topic": "Validate: rules and limits",
        "question": "Why is the try inside the loop and not outside?",
        "ask": "One record is bad. What happens to the other {matches_minus_one}?",
        "answer": "Inside the loop only the bad record is left out and the loop goes on. Outside, one bad record would stop all the others.",
        "file": "src/validate.py",
        "code": "try:",
        "lines": 4
    },
    {
        "topic": "Validate: rules and limits",
        "question": "Why is overs a text and not a number?",
        "ask": "Is 3.4 overs more than 3 and a half overs?",
        "answer": "Yes, 3.4 means 3 overs and 4 balls, and half an over is only 3 balls. It is not a normal decimal number, so we keep the text and count balls in the notebook.",
        "file": "src/validate.py",
        "code": "overs: str",
        "lines": 1
    },
    {
        "topic": "Validate: rules and limits",
        "question": "No record was rejected. Is your validation useless?",
        "ask": "Can you prove that your rules work?",
        "answer": "No. It protects us from bad data in the future. `python -m src.show_rejected` sends 3 wrong records and shows that they are rejected.",
        "file": "src/show_rejected.py",
        "code": "negative_runs =",
        "lines": 3
    },
    {
        "topic": "Load: files",
        "question": "What happens if you run the pipeline twice?",
        "ask": "I start your program 10 times. How many matches are in the file?",
        "answer": "Still {matches}. `to_csv` replaces the file, it does not add rows.",
        "file": "src/load.py",
        "code": "matches_df.to_csv(",
        "lines": 4
    },
    {
        "topic": "Load: files",
        "question": "Why does one player row need three columns to be unique?",
        "ask": "Is player_id alone not enough?",
        "answer": "A player plays in many matches, and he can bat again in a super over. Only match, innings and player together are unique.",
        "file": "src/load.py",
        "code": "subset=[\"match_id\", \"innings_number\", \"player_id\"]",
        "lines": 1
    },
    {
        "topic": "Load: files",
        "question": "What is the purpose of index=False?",
        "ask": "What is the extra column that I often see in other CSV files?",
        "answer": "pandas would save its row numbers 0, 1, 2 as an extra column. We do not need them.",
        "file": "src/load.py",
        "code": "index=False",
        "lines": 1
    },
    {
        "topic": "EDA: meaning of the numbers",
        "question": "Why do you group by player_id?",
        "ask": "Two players are both called Mohammad Irfan. What does your code do?",
        "answer": "It keeps them apart, because every player has his own ID. By name, their runs or wickets would be mixed.",
        "file": "notebooks/cricket_eda.ipynb",
        "code": "batting.groupby(\"player_id\")",
        "lines": 1
    },
    {
        "topic": "EDA: meaning of the numbers",
        "question": "Why a minimum of 300 balls?",
        "ask": "Who has the best strike rate, and is this fair?",
        "answer": "A player with 3 balls can have a very high strike rate by luck. With at least 300 balls the comparison is fair. 300 is our own choice.",
        "file": "notebooks/cricket_eda.ipynb",
        "code": "regular_batters = batters[",
        "lines": 1
    },
    {
        "topic": "EDA: meaning of the numbers",
        "question": "How do you join two tables?",
        "ask": "The batting file has no season. How did you find sixes per season?",
        "answer": "With `merge` on `match_id`. It takes the season from the matches table and adds it to every batting row.",
        "file": "notebooks/cricket_eda.ipynb",
        "code": "batting_with_season = batting.merge(",
        "lines": 1
    },
    {
        "topic": "EDA: meaning of the numbers",
        "question": "Many dismissal values are empty. Is your data broken?",
        "ask": "Did you forget to clean this column?",
        "answer": "No. Empty means the batter was not out, so we write `not out` in the notebook before counting.",
        "file": "notebooks/cricket_eda.ipynb",
        "code": "dismissals = batting[\"dismissal_type\"]",
        "lines": 1
    }
]


def show_class_questions():

    values = get_values()
    topics = list(dict.fromkeys(item["topic"] for item in CLASS_QUESTIONS))

    left, right = st.columns([2, 1], vertical_alignment="bottom")
    topic = left.selectbox("Topic", topics, key="class_topic")
    practice = right.toggle("Hide the answers", key="class_practice")

    st.write("Sir may ask these in an indirect way. The second question shows how.")

    for item in CLASS_QUESTIONS:

        if item["topic"] != topic:
            continue

        with st.expander(item["question"].format(**values)):

            st.markdown(f"**He can also ask:** {item['ask'].format(**values)}")

            line, code = get_code(item["file"], item["code"], item["lines"])
            place = item["file"]

            if not place.endswith(".ipynb"):
                place += f", line {line}"

            st.caption(place)
            st.code(code, language="python", wrap_lines=True)

            if practice:
                st.write("Answer aloud, then show the answers.")
            else:
                st.markdown(item["answer"].format(**values))
