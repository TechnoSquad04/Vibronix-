"""VibroVision — condition monitoring decision-support dashboard."""
from __future__ import annotations
import streamlit as st

st.set_page_config(page_title="VibroVision", page_icon="◉", layout="wide")
st.title("VibroVision")
st.subheader("Rotating machinery condition monitoring")
st.info("Use the sidebar to select Overview, Live Monitor, or Frequency Analysis.")
st.warning("Decision support only — this application is not a certified diagnosis system.")

