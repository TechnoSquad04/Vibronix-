import numpy as np
from processing.signal import amplitude_spectrum, frequency_domain_integrate

def test_sine_fft_amplitude():
    fs, frequency, amplitude = 3200, 50, 3.0
    t = np.arange(fs * 2) / fs
    f, a = amplitude_spectrum(amplitude * np.sin(2*np.pi*frequency*t), fs)
    assert abs(a[np.argmin(abs(f-frequency))] - amplitude) < 0.02

def test_frequency_domain_velocity():
    fs, frequency, acceleration = 3200, 50, 4.0
    t = np.arange(fs * 2) / fs
    velocity = frequency_domain_integrate(acceleration*np.sin(2*np.pi*frequency*t), fs, highpass_hz=3)
    assert abs(np.sqrt(np.mean(velocity**2)) - acceleration/(2*np.pi*frequency*np.sqrt(2))) < 0.003

