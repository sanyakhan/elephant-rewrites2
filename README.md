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

## Streamlit Community Cloud

Select this repository, branch `main`, and main file `streamlit_app.py`.
All 500 dilemmas load automatically from the bundled snapshot.

## Rebuild the snapshot

Run `python build_snapshot.py /path/to/combined_500_paired_results.jsonl` with
the study export and its adjacent `completion_verification.json`. The builder
checks the source hash, case count, run, and prompt stance. The snapshot
contains the story versions, saved verdicts, case IDs, and cohort labels shown
in the dashboard.
