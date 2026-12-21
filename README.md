# VibroVision

Academic rotating-machinery condition-monitoring application using simulated vibration data. The Phase 1 UI includes a health overview, a live simulated monitor, and frequency/envelope analysis.

## Run

```bash
python -m venv .venv
.venv\\Scripts\\activate  # Windows
pip install -r requirements.txt
streamlit run app.py
```

Run automated checks with `pytest`. Measurements use metric units: m/s², mm/s, µm, Hz, and RPM.

> Decision support only; not a certified diagnosis system. Frequency-domain integration is used for velocity and displacement to control drift.

