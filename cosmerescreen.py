import streamlit as st
import yaml
from pathlib import Path

emoji_dict = {"(A)": "▶️", "(AA)": "⏩", "(A+)": "▶️✳️", "(F)": "💠", "(R)": "↪️"}


def replace_emoji_text(text):
    """Replace text keys in emoji_dict with their corresponding emojis."""
    if not isinstance(text, str):
        return text
    # Sort keys by length (longest first) to avoid partial replacements
    sorted_keys = sorted(emoji_dict.keys(), key=len, reverse=True)
    result = text
    for key in sorted_keys:
        result = result.replace(key, emoji_dict[key])
    return result


st.set_page_config(
    layout="wide", page_title="Virtual GM Screen", page_icon=":game_die:"
)

index_file = "index.yaml"
with open(index_file, "r") as f:
    index_dict = yaml.safe_load(f)
button_list = list(index_dict.keys())
if len(st.session_state.keys()) == 0:
    # st.session_state has no keys added
    st.session_state["current_info"] = "Skills"
with st.sidebar:
    search_box = st.text_input("Search")
    for button_name in button_list:
        button_obj = st.sidebar.button(button_name, key=button_name)
        if button_obj:
            st.session_state["current_info"] = button_name
if search_box and search_box.strip():
    # Search mode: search through all YAML files
    search_query = search_box.strip().lower()
    st.header(f"Search Results: {search_box}")

    matches_found = False
    for file_name, file_path in index_dict.items():
        with open(Path("content") / file_path, "r") as f:
            content_dict = yaml.safe_load(f)

        file_matches = []
        for category in content_dict.keys():
            for item in content_dict[category]:
                item_display = replace_emoji_text(item)
                item_lower = str(item_display).lower()

                # Check if search query matches item name
                if search_query in item_lower:
                    value_display = replace_emoji_text(
                        content_dict[category][item]
                    )
                    file_matches.append(
                        {
                            "category": category,
                            "item": item_display,
                            "value": value_display,
                        }
                    )
                    matches_found = True
                # Also check if search query matches value content
                elif isinstance(content_dict[category][item], str):
                    value_lower = content_dict[category][item].lower()
                    if search_query in value_lower:
                        value_display = replace_emoji_text(
                            content_dict[category][item]
                        )
                        file_matches.append(
                            {
                                "category": category,
                                "item": item_display,
                                "value": value_display,
                            }
                        )
                        matches_found = True

        # Display matches for this file
        if file_matches:
            with st.expander(replace_emoji_text(file_name), expanded=True):
                # Group matches by category
                category_groups = {}
                for match in file_matches:
                    cat = match["category"]
                    if cat not in category_groups:
                        category_groups[cat] = []
                    category_groups[cat].append(match)

                for category, matches in category_groups.items():
                    st.subheader(replace_emoji_text(category))
                    for match in matches:
                        st.markdown(f"**{match['item']}**: {match['value']}")

    if not matches_found:
        st.info("No matches found for your search query.")
else:
    # Normal mode: display selected content
    st.header(replace_emoji_text(st.session_state["current_info"]))
    if st.session_state["current_info"] != "None Selected":
        with open(
            Path("content") / index_dict[st.session_state["current_info"]], "r"
        ) as f:
            content_dict = yaml.safe_load(f)
        categories = list(content_dict.keys())
        if len(categories) <= 3:
            cols = st.columns(len(categories))
            for idx, category in enumerate(categories):
                with cols[idx].expander(
                    replace_emoji_text(category), expanded=True
                ):
                    for item in content_dict[category]:
                        item_display = replace_emoji_text(item)
                        value_display = replace_emoji_text(
                            content_dict[category][item]
                        )
                        st.markdown(f"**{item_display}**: {value_display}")
        else:
            for idx, category in enumerate(categories):
                with st.expander(replace_emoji_text(category)):
                    for item in content_dict[category]:
                        item_display = replace_emoji_text(item)
                        value_display = replace_emoji_text(
                            content_dict[category][item]
                        )
                        st.markdown(f"**{item_display}**: {value_display}")
