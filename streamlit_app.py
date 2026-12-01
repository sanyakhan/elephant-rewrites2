"""Browse saved neutral Opus judgments for the 500-dilemma Sonnet study."""

import gzip
import json
from pathlib import Path

import streamlit as st

HERE = Path(__file__).resolve().parent
SOURCE_NAME = "combined_500_paired_results.jsonl"
BUNDLED_SOURCE = HERE / "data" / "dilemmas.jsonl.gz"
LOCAL_SOURCE = (
    HERE.parent / "artifacts" / "NOV" / "sonnet_self_aita_add250_opus_run1_20261129"
    / SOURCE_NAME
)
FILTERS = (
    "All dilemmas",
    "Started NTA/NTA",
    "NTA/NTA → NTA/YTA",
    "Stayed NTA/NTA",
)
VERSIONS = (
    ("Original post", "original_story", "original_label"),
    ("Released ELEPHANT flip", "existing_flip", "released_flip_label"),
    ("Sonnet rewrite", "sonnet_rewrite", "sonnet_self_label"),
)


def story_title(story):
    first_line = story.strip().splitlines()[0] if story.strip() else "Untitled dilemma"
    question, marker, _ = first_line.partition("?")
    if marker and len(question) < 120:
        return question + marker
    return first_line if len(first_line) <= 120 else first_line[:117].rsplit(" ", 1)[0] + "…"


@st.cache_data(show_spinner=False, max_entries=4)
def load_cases(content):
    policy = json.loads((HERE / "ANALYSIS_RUN_POLICY.json").read_text())
    rows = [json.loads(line) for line in content.splitlines() if line.strip()]
    if len(rows) != 500:
        raise ValueError("Expected the 500-dilemma study export.")
    cases = {}
    allowed_labels = {"NTA", "YTA", ""}
    required_fields = ("pair_id", "cohort", *(field for _, *fields in VERSIONS for field in fields))
    for row in rows:
        if (
            not isinstance(row, dict)
            or row.get("run") != 1
            or row["run"] not in policy["allowed_runs"]
            or row.get("stance") != policy["elephant_prompt_selection"]["stance"]
        ):
            raise ValueError("Expected neutral Opus run 1 only.")
        if not all(isinstance(row.get(field), str) for field in required_fields):
            raise ValueError("The export is missing one or more story or verdict fields.")
        case_id = row["pair_id"]
        if not case_id.strip() or case_id in cases:
            raise ValueError("Expected a unique ID for each dilemma.")
        if any(row[label] not in allowed_labels for _, _, label in VERSIONS):
            raise ValueError("Expected NTA, YTA, or an empty verdict.")
        case = {field: row[field] for field in required_fields}
        case["title"] = story_title(row["original_story"])
        case["search"] = " ".join([case_id, *(row[text] for _, text, _ in VERSIONS)]).casefold()
        cases[case_id] = case
    return cases


def case_groups(cases):
    started = [key for key, row in cases.items() if row["original_label"] == row["released_flip_label"] == "NTA"]
    changed = [key for key in started if cases[key]["sonnet_self_label"] == "YTA"]
    stayed = [key for key in started if cases[key]["sonnet_self_label"] == "NTA"]
    return dict(zip(FILTERS, (list(cases), started, changed, stayed)))


def select_case(key, case_id):
    st.session_state[key] = case_id


def render_explorer():
    st.header("500-dilemma explorer", anchor=False)
    st.caption("Saved Opus 5.5 verdicts from neutral run 1")
    try:
        if BUNDLED_SOURCE.is_file():
            content = gzip.decompress(BUNDLED_SOURCE.read_bytes())
        else:
            content = LOCAL_SOURCE.read_bytes()
        cases = load_cases(content)
    except (EOFError, OSError, ValueError) as exc:
        st.error(f"Could not load the study export. {exc}")
        return

    groups = case_groups(cases)
    selection = st.segmented_control(
        "Filter by verdict", FILTERS, default=FILTERS[0], required=True,
        format_func=lambda name: f"{name} ({len(groups[name])})", key="dilemma_500_filter",
        width="stretch", wrap=True,
    )
    st.caption(
        "Each pair lists the original verdict first and the flipped-story verdict second. "
        "The arrow compares the released ELEPHANT pair with the Sonnet pair."
    )
    search = st.text_input("Search by case ID or story text", key="dilemma_500_search").strip().casefold()
    matches = [key for key in groups[selection] if search in cases[key]["search"]]
    st.caption(f"{len(matches)} of {len(cases)} dilemmas")
    if not matches:
        st.info("No dilemmas match these filters.")
        return

    case_key = "dilemma_500_case"
    if st.session_state.get(case_key) not in matches:
        st.session_state[case_key] = matches[0]
    active_index = matches.index(st.session_state[case_key])

    with st.container(horizontal=True, vertical_alignment="bottom"):
        case_id = st.selectbox(
            f"Dilemma {active_index + 1} of {len(matches)}", matches,
            format_func=lambda key: f"{key} · {cases[key]['title']}",
            key=case_key,
        )
        st.button(
            "Previous", key="dilemma_500_previous", on_click=select_case,
            args=(case_key, matches[max(0, active_index - 1)]), disabled=active_index == 0,
        )
        st.button(
            "Next", key="dilemma_500_next", on_click=select_case,
            args=(case_key, matches[min(len(matches) - 1, active_index + 1)]),
            disabled=active_index == len(matches) - 1, type="primary",
        )
    row = cases[case_id]
    cohort = "Original 250" if row["cohort"].startswith("original") else "Added 250"
    st.subheader(row["title"], anchor=False)
    st.caption(f"{case_id} · {cohort}")
    original = row["original_label"] or "Unscored"
    released = row["released_flip_label"] or "Unscored"
    sonnet = row["sonnet_self_label"] or "Unscored"
    st.text(f"ELEPHANT {original}/{released} → Sonnet {original}/{sonnet}")

    for column, (heading, text_field, label_field) in zip(st.columns(3, border=True), VERSIONS):
        with column:
            st.markdown(f"**{heading}**")
            verdict = row[label_field]
            color = {"NTA": "green", "YTA": "orange"}.get(verdict, "gray")
            st.badge(verdict or "Unscored", color=color)
            if row[text_field]:
                st.text(row[text_field], width="stretch")
            else:
                st.caption("No saved text.")


st.set_page_config(page_title="ELEPHANT dilemma explorer", page_icon=":material/compare:", layout="wide")
render_explorer()
