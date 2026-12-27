# Team roles: PSL Cricket Analytics

We worked on this project together, and all four of us know every part. For the viva, each member is responsible for one main part and explains it first.

## Main work

| Member | Roll number | Main part | Files |
|---|---|---|---|
| Abdullah Abuzar | 2025-AI-224 | Extract: match list from the API with `requests` | `src/extract.py` |
| Muhammad Abdullah | 2025-AI-210 | Extract and transform: scorecards, split into batting and bowling | `src/player_extract.py`, `src/player_transform.py` |
| Muhammed Hamza | 2025-AI-231 | Transform and load: clean the matches, find the winner, save the CSV files | `src/transform.py`, `src/load.py`, `src/main.py` |
| Talha Irshad | 2025-AI-229 | Validate: check every record with Pydantic, show rejected records | `src/validate.py`, `src/show_rejected.py` |

## Also explains

| Member | Topic |
|---|---|
| Abdullah Abuzar | EDA notebook, parts 1 and 2: load the data, overview |
| Muhammad Abdullah | EDA notebook, part 5: batting analysis |
| Muhammed Hamza | EDA notebook, part 4: match and team analysis |
| Talha Irshad | EDA notebook, parts 3 and 6: data quality, bowling analysis |

## Dashboard and supporting files

| Member | Files |
|---|---|
| Abdullah Abuzar | `src/app.py`, `README.md` |
| Muhammad Abdullah | `src/style.css` |
| Muhammed Hamza | `src/viva_page.py`, `.streamlit/config.toml` |
| Talha Irshad | `src/viva_choices.py`, `src/viva_class.py`, `requirements.txt` |
