
import io
import contextlib
import re

import streamlit as st
import bakers


# --------------------------------------------------
# CLEAN BUSINESS ANSWER FORMAT
# --------------------------------------------------

def clean_answer(raw_text):

    cleaned_lines = []

    for line in raw_text.splitlines():

        line = line.strip()

        # Remove separator lines such as ===== or -----
        if re.fullmatch(r"[=\-_]{3,}", line):
            continue

        # Remove Markdown heading symbols
        line = re.sub(r"^#{1,6}\s*", "", line)

        # Remove decorative symbols at the beginning
        line = line.strip(" =-_")

        if line:
            cleaned_lines.append(line)

    answer = "\n".join(cleaned_lines)

    # Improve spacing between sections
    answer = re.sub(r"\n{3,}", "\n\n", answer)

    return answer.strip()


# --------------------------------------------------
# GET BUSINESS ANSWER
# --------------------------------------------------

def get_business_answer(question, data):

    output = io.StringIO()

    try:

        with contextlib.redirect_stdout(output):

            result = bakers.answer_question(
                question,
                data
            )

        raw_answer = output.getvalue().strip()

        if raw_answer:
            return clean_answer(raw_answer)

        if result is not None:
            return clean_answer(str(result))

        return "No answer was generated for this question."

    except Exception as error:

        return f"Unable to analyse the question: {error}"


# --------------------------------------------------
# CHAT INTERFACE
# --------------------------------------------------

def show_chat(data):

    st.markdown("""
    <div class="dashboard-heading">
        <h1>RETAILBRAIN AI</h1>
        <p>Your Bake Bliss Business Assistant</p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("## Ask your business questions")

    st.caption(
        "Ask about revenue, products, stores, dates and sales performance."
    )

    if "retailbrain_messages" not in st.session_state:
        st.session_state.retailbrain_messages = []

    # Suggested questions
    with st.expander("Suggested Questions"):

        suggestions = [
            "Which store generated the highest revenue?",
            "Which product generated the lowest revenue?",
            "Show the top 5 products by revenue.",
            "Which date had the highest sales?",
            "Compare the revenue of both stores.",
            "How much revenue came from online sales?"
        ]

        for index, suggestion in enumerate(suggestions):

            if st.button(
                suggestion,
                key=f"suggestion_{index}",
                use_container_width=True
            ):

                st.session_state.pending_question = suggestion
                st.rerun()

    # Clear chat
    col1, col2 = st.columns([5, 1])

    with col2:

        if st.button("Clear Chat", use_container_width=True):

            st.session_state.retailbrain_messages = []

            if "pending_question" in st.session_state:
                del st.session_state.pending_question

            st.rerun()

    # Display chat history
    for message in st.session_state.retailbrain_messages:

        with st.chat_message(message["role"]):

            st.text(message["content"])

    # Question input
    question = st.chat_input(
        "Ask RetailBrain AI about your sales..."
    )

    if "pending_question" in st.session_state:

        question = st.session_state.pending_question

        del st.session_state.pending_question

    if question:

        st.session_state.retailbrain_messages.append({
            "role": "user",
            "content": question
        })

        with st.chat_message("user"):
            st.write(question)

        with st.chat_message("assistant"):

            with st.spinner("Analysing your sales data..."):

                answer = get_business_answer(
                    question,
                    data
                )

            st.text(answer)

        st.session_state.retailbrain_messages.append({
            "role": "assistant",
            "content": answer
        })
