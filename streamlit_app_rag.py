import base64
from pathlib import Path

import streamlit as st

from rag_main import answer


BACKGROUND_IMAGE = Path(
    r"C:\Users\Shobana\Downloads\—Pngtree—agency protecting a family home_15510548.png"
)


def clear_query():
    st.session_state["q"] = ""
    st.session_state["answer_result"] = None


background_data = base64.b64encode(BACKGROUND_IMAGE.read_bytes()).decode("ascii")
st.html(
    f"""
    <style>
    .st-key-app-background {{
        position: fixed;
        inset: 0;
        width: 100vw;
        height: 100vh;
        overflow-y: auto;
        box-sizing: border-box;
        min-height: 100vh;
        padding: 2rem;
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: safe center;
        text-align: center;
        background-image:
            linear-gradient(rgba(255, 255, 255, 0.78), rgba(255, 255, 255, 0.78)),
            url("data:image/png;base64,{background_data}");
        background-position: center;
        background-repeat: no-repeat;
        background-size: cover;
    }}

    .st-key-app-background * {{
        text-align: center;
    }}

    .st-key-app-background .st-key-answer-output,
    .st-key-app-background .st-key-answer-output * {{
        text-align: left;
    }}

    .st-key-app-background .st-key-answer-output {{
        max-width: 100%;
        margin: 0 auto;
    }}

    .st-key-app-background .st-key-answer-output ol {{
        padding-left: 1.5rem;
    }}
    </style>
    """
)

with st.container(key="app-background"):
    st.title("PolicyLens: Ask Questions, Compare Car Insurance")
    st.caption("Compare Car Insurance with RAG: HDFC ERGO vs AIG vs Digit.  Answers come only from the uploaded policy documents.")

    examples = ["What is not covered?", "How does No Claim Bonus work?", "Towing limits"]
    with st.container(
        horizontal=True,
        horizontal_alignment="center",
        gap=None,
    ):
        for ex in examples:
            if st.button(ex):
                st.session_state["q"] = ex

    with st.container(
        horizontal=True,
        horizontal_alignment="center",
        vertical_alignment="center",
    ):
        with st.form(key="query-form", border=False, width=700):
            query = st.text_input(
                "Ask about car insurance",
                key="q",
                placeholder="Ask a question about car insurance",
            )
            with st.container(horizontal=True, horizontal_alignment="center"):
                submitted = st.form_submit_button("Submit", type="primary")
                cleared = st.form_submit_button("Clear", on_click=clear_query)

    if submitted and not cleared:
        if not query.strip():
            st.warning("Enter a question before submitting.")
        else:
            with st.spinner("Searching policies..."):
                st.session_state["answer_result"] = answer(query)

    result = st.session_state.get("answer_result")
    if result:
        with st.container(key="answer-output", width=900):
            st.markdown(result)