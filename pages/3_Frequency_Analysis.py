from __future__ import annotations
import streamlit as st
import plotly.graph_objects as go
from sources import SimulatedSource
from processing.machinery import bearing_frequencies
from processing.signal import amplitude_spectrum, envelope_spectrum

st.set_page_config(page_title="Frequency Analysis · VibroVision", layout="wide")
st.title("Frequency analysis")
rpm = st.sidebar.number_input("Shaft speed (RPM)", 300, 6000, 1500, 50)
fault = st.sidebar.selectbox("Simulated condition", ["healthy", "unbalance", "misalignment", "bearing_defect", "gear_fault", "oil_whirl", "looseness"])
record = SimulatedSource(rpm=float(rpm), fault=fault, severity=.6).acquire(); x = record.acceleration[:, 0]
freq, amp = amplitude_spectrum(x, record.sample_rate_hz); env_f, env_a = envelope_spectrum(x, record.sample_rate_hz)
shaft = rpm/60; bearing = bearing_frequencies(rpm, 8, 8, 40); markers = {"1×": shaft, "2×": 2*shaft, "3×": 3*shaft, "BPFO": bearing["BPFO"], "BPFI": bearing["BPFI"], "GMF": 24*shaft}
def chart(f, a, title, limit):
    figure = go.Figure(go.Scatter(x=f, y=a, mode="lines", line=dict(color="#00a8a8")))
    figure.add_vrect(x0=.4*shaft, x1=.5*shaft, fillcolor="#8c6cff", opacity=.12, line_width=0, annotation_text="Sub-sync")
    figure.add_vrect(x0=.95*shaft, x1=1.05*shaft, fillcolor="#00a8a8", opacity=.12, line_width=0, annotation_text="1×")
    figure.add_vrect(x0=2*shaft, x1=3.1*shaft, fillcolor="#ffad42", opacity=.1, line_width=0, annotation_text="Harmonics")
    for label, value in markers.items(): figure.add_vline(x=value, line_dash="dot", line_color="#cc4b37", annotation_text=label)
    figure.update_layout(title=title, xaxis_title="Frequency (Hz)", yaxis_title="Amplitude (m/s²)", height=360, margin=dict(l=30,r=20,t=45,b=30)); figure.update_xaxes(range=[0, limit])
    return figure
st.plotly_chart(chart(freq, amp, "Acceleration amplitude spectrum", min(1200, record.sample_rate_hz/2)), use_container_width=True)
st.plotly_chart(chart(env_f, env_a, "Envelope spectrum", 500), use_container_width=True)
st.caption("Markers show running-speed, bearing and gear-mesh characteristic frequencies. Amplitudes are simulated and are for demonstration.")

