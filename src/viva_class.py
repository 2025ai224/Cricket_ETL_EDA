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
