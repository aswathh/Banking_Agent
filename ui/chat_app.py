import uuid

import requests
import streamlit as st

st.title("Banking Assistant")
st.session_state.setdefault("session_id", str(uuid.uuid4()))
st.session_state.setdefault("messages", [])

for role, text in st.session_state.messages:
    st.chat_message(role).text(text)

if prompt := st.chat_input("How can I help?"):
    st.chat_message("user").text(prompt)
    response = requests.post(
        "http://127.0.0.1:8000/chat",
        json={"session_id": st.session_state.session_id, "message": prompt},
        timeout=120,
    )
    reply = response.json()["reply"] if response.ok else f"Error {response.status_code}"
    st.chat_message("assistant").text(reply)
    st.session_state.messages += [("user", prompt), ("assistant", reply)]