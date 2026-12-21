"""Feature extraction used by dashboards and later ML pipeline."""
from __future__ import annotations
import numpy as np
from scipy.stats import kurtosis, skew
from .signal import amplitude_spectrum


def time_domain_features(values: np.ndarray) -> dict[str, float]:
    x = np.asarray(values, dtype=float); rms = float(np.sqrt(np.mean(x*x))); peak = float(np.max(np.abs(x)))
    return {"rms": rms, "peak": peak, "crest_factor": peak/rms if rms else 0.0,
            "kurtosis": float(kurtosis(x, fisher=False)), "skewness": float(skew(x))}


def running_speed_amplitudes(values: np.ndarray, sample_rate_hz: float, rpm: float,
                             characteristic_frequencies: dict[str, float] | None = None) -> dict[str, float]:
    freq, amp = amplitude_spectrum(values, sample_rate_hz)
    targets = {"1x": rpm/60, "2x": rpm/30, "3x": rpm/20}
    if characteristic_frequencies: targets.update(characteristic_frequencies)
    return {name: float(amp[np.argmin(np.abs(freq-target))]) for name, target in targets.items()}

