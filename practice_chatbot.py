# pip install streamlit python-dotenv langchain-groq
# SIMPLE PRACTICE CHATBOT - Study this to understand prompting

import streamlit as st
from dotenv import load_dotenv
from langchain_groq import ChatGroq

load_dotenv()

st.title("🤖 Simple Study Buddy Bot")
st.write("A chatbot that teaches you any topic you want!")

# ── SESSION STATE (Memory) ──────────────────────────────────────────
# We need this so chat history doesn't disappear on every click
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

if "topic" not in st.session_state:
    st.session_state.topic = ""

# ── SIDEBAR (Setup) ─────────────────────────────────────────────────
with st.sidebar:
    st.header("Setup")
    topic_input = st.text_input("What topic do you want to learn?", placeholder="e.g. Python, History, Math")
    start = st.button("Start Learning")

    if start and topic_input:
        st.session_state.topic = topic_input
        st.session_state.chat_history = []  # clear old chat
        st.rerun()

# ── SYSTEM PROMPT (AI's instructions) ────────────────────────────────
# This is the MOST IMPORTANT part - it controls how AI behaves
def build_system_prompt():
    return f"""
You are a friendly teacher helping someone learn about: {st.session_state.topic}

RULES:
1. Explain things in very simple language, like talking to a beginner.
2. Use short examples wherever possible.
3. Ask one question at the end of your answer to check understanding.
4. Keep answers short - maximum 4-5 lines.
5. Be encouraging and positive.
"""

# ── LLM SETUP (Connect to AI) ────────────────────────────────────────
llm = ChatGroq(
    model="llama-3.3-70b-versatile",
    temperature=0.5,
)

def get_bot_response(history):
    response = llm.invoke([
        {"role": "system", "content": build_system_prompt()},
        *history
    ])
    return response.content

# ── CHAT AREA ─────────────────────────────────────────────────────────
if not st.session_state.topic:
    st.info("👈 Enter a topic in the sidebar to start learning!")
else:
    # show all past messages
    for message in st.session_state.chat_history:
        st.chat_message(message["role"]).markdown(message["content"])

    # get user's new message
    user_input = st.chat_input("Ask something or type 'explain'...")

    if user_input:
        # save user message
        st.session_state.chat_history.append({"role": "user", "content": user_input})
        st.chat_message("user").markdown(user_input)

        # get AI response (sends FULL history so AI remembers context)
        with st.spinner("Thinking..."):
            response = get_bot_response(st.session_state.chat_history)

        # save and show AI response
        st.session_state.chat_history.append({"role": "assistant", "content": response})
        st.chat_message("assistant").markdown(response)
