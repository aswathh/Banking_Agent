import uuid

import os

import requests
import streamlit as st

API = os.getenv("API_URL", "http://127.0.0.1:8000")

st.title("Banking Assistant")

if "token" not in st.session_state:
    customer_id = st.text_input("Customer ID")
    password = st.text_input("Password", type="password")
    if st.button("Log in"):
        r = requests.post(f"{API}/login", timeout=30,
                          json={"customer_id": customer_id, "password": password})
        if r.ok:
            st.session_state.token = r.json()["token"]
            st.session_state.session_id = str(uuid.uuid4())
            st.session_state.messages = []
            st.rerun()
        st.error("Login failed")
    st.stop()

if st.sidebar.button("Log out"):
    st.session_state.clear()
    st.rerun()

for role, text in st.session_state.messages:
    st.chat_message(role).text(text)

if prompt := st.chat_input("How can I help?"):
    st.chat_message("user").text(prompt)
    response = requests.post(
        f"{API}/chat",
        json={"session_id": st.session_state.session_id, "message": prompt},
        headers={"Authorization": f"Bearer {st.session_state.token}"},
        timeout=120,
    )
    if response.status_code == 401:
        st.session_state.clear()
        st.rerun()
    reply = response.json()["reply"] if response.ok else f"Error {response.status_code}"
    st.chat_message("assistant").text(reply)
    st.session_state.messages += [("user", prompt), ("assistant", reply)]