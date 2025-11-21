# -*- coding: utf-8 -*-
"""
Created on Fri Nov 21 15:54:53 2025

@author: LENEVO X250
"""

import streamlit as st
import hashlib
import requests
import pandas as pd

API_URL = "https://script.google.com/macros/s/AKfycbyNZNOE1DYNbd4GbGTISJsGrnJ4PYCuip0yjSw3Lr8KkD6-kadKI9mfpKNfiAHEWb0Osw/exec"

def compute_commit_hash(uniid, number, nonce):
    s = f"{uniid}{number}{nonce}"
    return hashlib.sha256(s.encode()).hexdigest()

def commit(uniid, number, nonce):
    commit_hash = compute_commit_hash(uniid, number, nonce)
    resp = requests.post(API_URL, data={"kind": "commit", "uniid": uniid, "commit": commit_hash})
    return commit_hash, resp.text

def reveal(uniid, number, nonce):
    resp = requests.post(API_URL, data={"kind": "reveal", "uniid": uniid, "number": number, "nonce": nonce})
    return resp.text

def get_commits():
    return pd.read_csv(API_URL + "?table=commits")

def get_reveals():
    return pd.read_csv(API_URL + "?table=reveals")

def sidebar():
    st.sidebar.title("🎲 Beauty Contest DApp")
    st.sidebar.caption("A trustless, transparent game based on blockchain and game theory. Play and see who guesses closest to the target average!")
    st.sidebar.markdown("---")
    st.sidebar.info("Now with a fresh look!")

def fancy_header():
    st.markdown(
        """
        <style>
        .main {background-color: #20233a;}
        .stButton button {background: linear-gradient(90deg, #6a11cb 0%, #2575fc 100%); color: #fff; border-radius: 25px;}
        .stTextInput > div > input {border: 2px solid #6a11cb;}
        .block-container {padding: 2.5rem;}
        </style>
        """, unsafe_allow_html=True
    )
    st.image("https://images.unsplash.com/photo-1461749280684-dccba630e2f6", use_column_width=True)
    st.title("🌈 Reimagined Beauty Contest")
    st.markdown("##### Where **game theory** meets **blockchain** — Stylish & Trustless!")

sidebar()
fancy_header()

tab1, tab2, tab3 = st.tabs(["📝 Commit", "🔒 Reveal", "🏆 Leaderboard"])

with tab1:
    st.subheader("Commit Phase")
    uniid = st.text_input("Enter University ID")
    number = st.slider("Pick Your Guess (0-100)", 0, 100, 50)
    nonce = st.text_input("Choose a Secret Nonce", type="password")
    if st.button("Submit Commit"):
        if uniid and nonce:
            commit_hash, resp = commit(uniid, number, nonce)
            st.success(f"✅ Commit successful! Your hash: `{commit_hash}`")
            st.info("⚠️ **Save your nonce and uniid for the reveal phase!**")
        else:
            st.error("All fields required!")

with tab2:
    st.subheader("Reveal Phase")
    uniid_r = st.text_input("University ID (Reveal)")
    number_r = st.number_input("Your Guess (Reveal)", min_value=0, max_value=100, step=1)
    nonce_r = st.text_input("Secret Nonce (Reveal)", type="password")
    if st.button("Reveal"):
        resp = reveal(uniid_r, number_r, nonce_r)
        st.success(f"Reveal submitted! {resp}")
        st.info("Your guess and nonce have been matched with your commit if valid.")

with tab3:
    st.subheader("Leaderboard")
    st.markdown("Winners: Closest guesses to the **target average**.")
    try:
        reveals = get_reveals()
        if not reveals.empty:
            avg = reveals['number'].mean()
            target = 0.67 * avg
            reveals['distance'] = (reveals['number'] - target).abs()
            winners = reveals.sort_values('distance').head(3)
            st.metric("Class Average", f"{avg:.2f}")
            st.metric("Target (67% of avg)", f"{target:.2f}")
            st.dataframe(winners[['uniid', 'number', 'nonce', 'distance']].rename(
                columns={'uniid': 'ID', 'number': 'Guess', 'nonce': 'Nonce', 'distance': 'Dist to Target'}
            ), use_container_width=True)
        else:
            st.info("Leaderboard will show after reveals.")
    except Exception:
        st.warning("Leaderboard not released yet or API not accessible.")

st.markdown("**Powered by Streamlit ✨ | Blockchain | Keynesian theory | NEOMA Fintech**")
