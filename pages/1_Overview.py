from __future__ import annotations
import streamlit as st
import plotly.graph_objects as go
from sources import SimulatedSource
from processing.features import time_domain_features
from processing.signal import amplitude_spectrum, frequency_domain_integrate

st.set_page_config(page_title="Overview · VibroVision", layout="wide")
st.title("Health dashboard")
with st.sidebar:
    rpm = st.number_input("Shaft speed (RPM)", 300, 6000, 1500, 50)
    fault = st.selectbox("Simulated condition", ["healthy", "unbalance", "misalignment", "bearing_defect", "gear_fault", "oil_whirl", "looseness"])
    severity = st.slider("Severity", 0.0, 1.0, 0.35)
record = SimulatedSource(rpm=float(rpm), fault=fault, severity=severity).acquire()
x = record.acceleration[:, 0]; features = time_domain_features(x)
velocity = frequency_domain_integrate(x, record.sample_rate_hz)
velocity_rms = float((velocity @ velocity / len(velocity)) ** .5) * 1000
freq, amp = amplitude_spectrum(x, record.sample_rate_hz)
dominant = float(freq[1 + amp[1:].argmax()])
thresholds = (0.71, 1.8, 4.5)
zone = "A" if velocity_rms < thresholds[0] else "B" if velocity_rms < thresholds[1] else "C" if velocity_rms < thresholds[2] else "D"
health = max(0, min(100, round(100 - 17 * severity - 16 * max(0, ord(zone)-ord('A')))))
status = "Healthy" if zone == "A" else "Monitor" if zone == "B" else "Alarm"
recommendation = "Continue normal monitoring." if zone == "A" else "Inspect at the next planned maintenance interval." if zone == "B" else "Plan a prompt inspection; verify mounting, alignment and bearing condition."
cols = st.columns(5)
cols[0].metric("Health index", f"{health}/100", status)
cols[1].metric("Velocity RMS", f"{velocity_rms:.2f} mm/s", f"ISO Zone {zone}")
cols[2].metric("Dominant frequency", f"{dominant:.1f} Hz")
cols[3].metric("Peak acceleration", f"{features['peak']:.2f} m/s²")
cols[4].metric("Predicted condition", fault.replace("_", " ").title(), "Simulator input")
st.caption("Velocity is obtained by frequency-domain integration with a high-pass cutoff; this prevents low-frequency drift that would dominate naive time-domain integration.")
st.subheader("Maintenance recommendation")
st.write(recommendation)
figure = go.Figure(go.Scatter(x=record.timestamp_s[:1600], y=x[:1600], mode="lines", line=dict(color="#00a8a8")))
figure.update_layout(xaxis_title="Time (s)", yaxis_title="Acceleration (m/s²)", height=300, margin=dict(l=30,r=20,t=20,b=30))
st.plotly_chart(figure, use_container_width=True)

