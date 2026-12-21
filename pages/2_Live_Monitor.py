from __future__ import annotations
import streamlit as st
import plotly.graph_objects as go
from sources import SimulatedSource
from processing.signal import frequency_domain_integrate

st.set_page_config(page_title="Live Monitor · VibroVision", layout="wide")
st.title("Live monitor")
run = st.toggle("Acquisition running", value=True)
rpm = st.sidebar.number_input("Shaft speed (RPM)", 300, 6000, 1500, 50)
fault = st.sidebar.selectbox("Simulated condition", ["healthy", "unbalance", "misalignment", "bearing_defect", "gear_fault", "oil_whirl", "looseness"])
if run:
    record = SimulatedSource(rpm=float(rpm), fault=fault, severity=.45).acquire()
    acceleration = record.acceleration[:, 0]
    velocity = frequency_domain_integrate(acceleration, record.sample_rate_hz) * 1000
    displacement = frequency_domain_integrate(acceleration, record.sample_rate_hz, order=2) * 1e6
    fig = go.Figure()
    for data, label, colour in [(acceleration, "Acceleration (m/s²)", "#00a8a8"), (velocity, "Velocity (mm/s)", "#ffad42"), (displacement, "Displacement (µm)", "#8c6cff")]:
        fig.add_trace(go.Scatter(x=record.timestamp_s, y=data, name=label, line=dict(color=colour)))
    fig.update_layout(xaxis_title="Time (s)", yaxis_title="Amplitude", height=520)
    st.plotly_chart(fig, use_container_width=True)
    st.caption("Frequency-domain integration applies a 3 Hz high-pass cutoff to avoid integration drift.")
else:
    st.info("Acquisition stopped. Turn on the control to generate a rolling simulated record.")

