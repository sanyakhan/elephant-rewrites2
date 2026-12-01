# ELEPHANT dilemma explorer

Browse the 500 Sonnet study dilemmas and compare saved neutral Opus 5.5 run 1
verdicts on the original post, released ELEPHANT flip, and Sonnet rewrite.

The verdict filters show all 96 cases that started NTA/NTA, the 78 that
changed to NTA/YTA, and the 14 that stayed NTA/NTA. Four cases that started
NTA/NTA are missing a Sonnet verdict and appear in the starting group.

## Run locally

```sh
python -m pip install -r requirements.txt
streamlit run streamlit_app.py
```

The app finds the saved export automatically when the checkout is inside the
research workspace. Otherwise, choose `combined_500_paired_results.jsonl` using
the app's file picker. The study export is stored separately.

## Streamlit Community Cloud

Select this repository, branch `main`, and main file `streamlit_app.py`.
Choose the study export in the deployed app when you want to load it.
