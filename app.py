import streamlit as st
import pandas as pd
from rapidfuzz import process
import subprocess

# Load dataset
df = pd.read_csv("qualys_data.csv")
qid_lookup = {str(row.QID): row for _, row in df.iterrows()}

# Function to query Ollama
def ask_ollama(prompt, model="phi3"):
    result = subprocess.run(
        ["ollama", "run", model],
        input=prompt.encode("utf-8"),
        capture_output=True
    )
    return result.stdout.decode("utf-8")

# Streamlit UI
st.set_page_config(page_title="Qualys BOT", layout="centered")
st.title("🤖 Qualys BOT")

# Initialize chat history in session_state
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display all previous messages
for msg in st.session_state.messages:
    st.chat_message(msg["role"]).write(msg["content"])

# Input box
user_input = st.chat_input("Enter QID or Title of the vulnerability, or ask me anything")

if user_input:
    # Save user message
    st.session_state.messages.append({"role": "user", "content": user_input})
    st.chat_message("user").write(user_input)

    response = None

    # Check if input is QID
    if user_input.isdigit() and user_input in qid_lookup:
        row = qid_lookup[user_input]
        response = (
            f"**QID:** {row['QID']}\n\n"
            f"**Title:** {row['Title']}\n\n"
            f"**Severity:** {row['Severity']}\n\n"
            f"**Threat:** {row['Threat']}\n\n"
            f"**Impact:** {row['Impact']}\n\n"
            f"**Solution:** {row['Solution']}\n\n"
            "What else can I do for you?"
        )
    else:
        # Try fuzzy match on Title
        match = process.extractOne(user_input, df["Title"])
        if match and match[1] > 80:
            idx = match[2]
            row = df.iloc[idx]
            response = (
                f"**QID:** {row['QID']}\n\n"
                f"**Title:** {row['Title']}\n\n"
                f"**Severity:** {row['Severity']}\n\n"
                f"**Threat:** {row['Threat']}\n\n"
                f"**Impact:** {row['Impact']}\n\n"
                f"**Solution:** {row['Solution']}\n\n"
                "What else can I do for you?"
            )
        else:
            # If not a vulnerability, ask Ollama (Phi-3)
            response = ask_ollama(user_input, model="phi3")

    # Save assistant response
    st.session_state.messages.append({"role": "assistant", "content": response})
    st.chat_message("assistant").write(response)
