"""Signal conditioning, spectra and stable frequency-domain integration."""
from __future__ import annotations
import numpy as np
from scipy import signal


def preprocess_signal(values: np.ndarray) -> np.ndarray:
    """Remove DC offset and linear trend from a 1-D signal."""
    return signal.detrend(np.asarray(values, dtype=float), type="linear")


def amplitude_spectrum(values: np.ndarray, sample_rate_hz: float) -> tuple[np.ndarray, np.ndarray]:
    """One-sided Hann-window amplitude spectrum, corrected for window coherent gain."""
    x = preprocess_signal(values)
    n = len(x); window = signal.windows.hann(n, sym=False)
    spectrum = np.fft.rfft(x * window)
    amplitude = np.abs(spectrum) / window.sum()
    if n > 1: amplitude[1:-1 if n % 2 == 0 else None] *= 2
    return np.fft.rfftfreq(n, 1/sample_rate_hz), amplitude


def welch_spectrum(values: np.ndarray, sample_rate_hz: float) -> tuple[np.ndarray, np.ndarray]:
    """Welch RMS-amplitude density spectrum for lower-variance monitoring."""
    freq, psd = signal.welch(preprocess_signal(values), fs=sample_rate_hz, window="hann", nperseg=min(1024, len(values)))
    return freq, np.sqrt(psd)


def frequency_domain_integrate(values: np.ndarray, sample_rate_hz: float,
                               order: int = 1, highpass_hz: float = 3.0) -> np.ndarray:
    """Integrate acceleration in frequency domain; suppress low-frequency drift.

    Dividing by jω avoids the accumulated drift of naive time-domain integration.
    """
    x = preprocess_signal(values); n = len(x)
    frequencies = np.fft.rfftfreq(n, 1/sample_rate_hz)
    omega = 2*np.pi*frequencies
    spectrum = np.fft.rfft(x)
    transfer = np.zeros_like(spectrum, dtype=complex)
    valid = frequencies >= highpass_hz
    transfer[valid] = 1 / (1j * omega[valid]) ** order
    return np.fft.irfft(spectrum * transfer, n=n)


def envelope_spectrum(values: np.ndarray, sample_rate_hz: float) -> tuple[np.ndarray, np.ndarray]:
    """Return spectrum of the Hilbert envelope for bearing-modulation inspection."""
    envelope = np.abs(signal.hilbert(preprocess_signal(values)))
    return amplitude_spectrum(envelope, sample_rate_hz)

