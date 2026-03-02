import streamlit as st
import pandas as pd
from rapidfuzz import process

# Load dataset
df = pd.read_csv("qualys_data.csv")
qid_lookup = {str(row.QID): row for _, row in df.iterrows()}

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
user_input = st.chat_input("Enter QID or Title of the vulnerability")

if user_input:
    # Save user message
    st.session_state.messages.append({"role": "user", "content": user_input})
    st.chat_message("user").write(user_input)

    response = None

    # 1️⃣ Check if input is a numeric QID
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
        # 2️⃣ Fuzzy match on Title
        match = process.extractOne(user_input, df["Title"])
        if match and match[1] > 80:   # confidence threshold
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
            # 3️⃣ No match found
            response = "❌ No matching QID or Title found. Please try again."

    # Save assistant message
    st.session_state.messages.append({"role": "assistant", "content": response})
    st.chat_message("assistant").write(response)
