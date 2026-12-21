"""Physics-inspired rotating-machine vibration simulator."""
from __future__ import annotations

from dataclasses import dataclass
import numpy as np

from .base import DataSource, VibrationRecord
from processing.machinery import bearing_frequencies


@dataclass
class SimulatedSource(DataSource):
    """Generate repeatable tri-axial acceleration in SI units.

    Fault components intentionally reflect common diagnostic signatures.  This is
    a teaching/visualisation simulator, not a replacement for measured data.
    """
    sample_rate_hz: float = 3200.0
    duration_s: float = 2.0
    rpm: float = 1500.0
    fault: str = "healthy"
    severity: float = 0.35
    noise_level: float = 0.12
    seed: int | None = None
    bearing_balls: int = 8
    ball_diameter_mm: float = 8.0
    pitch_diameter_mm: float = 40.0
    contact_angle_deg: float = 0.0
    pinion_teeth: int = 24

    def acquire(self) -> VibrationRecord:
        rng = np.random.default_rng(self.seed)
        n = max(32, int(self.sample_rate_hz * self.duration_s))
        time = np.arange(n) / self.sample_rate_hz
        shaft_hz = self.rpm / 60.0
        sev = float(np.clip(self.severity, 0.0, 1.0))
        freqs = bearing_frequencies(self.rpm, self.bearing_balls,
                                   self.ball_diameter_mm, self.pitch_diameter_mm,
                                   self.contact_angle_deg)
        gmf = shaft_hz * self.pinion_teeth
        phase = rng.uniform(0, 2 * np.pi, 3)
        base = 0.40 * np.sin(2 * np.pi * shaft_hz * time + phase[0])
        base += 0.07 * np.sin(2 * np.pi * 2 * shaft_hz * time + phase[1])
        base += 0.03 * np.sin(2 * np.pi * 3 * shaft_hz * time + phase[2])
        signal = base.copy()

        def tone(frequency: float, amplitude: float) -> None:
            nonlocal signal
            if 0 < frequency < self.sample_rate_hz / 2:
                signal += amplitude * np.sin(2 * np.pi * frequency * time + rng.uniform(0, 2*np.pi))

        if self.fault == "unbalance":
            tone(shaft_hz, 2.2 * sev)
        elif self.fault == "misalignment":
            tone(shaft_hz, 0.8 * sev); tone(2 * shaft_hz, 1.8 * sev); tone(3 * shaft_hz, 0.7 * sev)
        elif self.fault == "bearing_defect":
            carrier = 700.0
            mod = 1 + 0.75 * sev * np.sin(2 * np.pi * freqs["BPFO"] * time)
            signal += 0.9 * sev * mod * np.sin(2 * np.pi * carrier * time)
            for impulse_time in np.arange(0, self.duration_s, 1 / freqs["BPFO"]):
                index = int(impulse_time * self.sample_rate_hz)
                width = min(12, n - index)
                if index < n: signal[index:index+width] += sev * np.exp(-np.arange(width)/3) * 4
        elif self.fault == "gear_fault":
            tone(gmf, 1.1 * sev); tone(gmf - shaft_hz, 0.6 * sev); tone(gmf + shaft_hz, 0.6 * sev)
        elif self.fault == "oil_whirl":
            tone(0.45 * shaft_hz, 1.5 * sev)
        elif self.fault == "looseness":
            tone(shaft_hz, 1.1 * sev); tone(2*shaft_hz, 1.0 * sev); tone(3*shaft_hz, 0.9 * sev)
            signal += 0.2 * sev * np.sign(np.sin(2*np.pi*shaft_hz*time))

        axes = np.column_stack((signal, 0.72*signal + 0.09*np.sin(2*np.pi*2*shaft_hz*time),
                                0.48*signal + 0.06*np.sin(2*np.pi*shaft_hz*time)))
        axes += rng.normal(0, self.noise_level, axes.shape)
        return VibrationRecord(time, axes, self.sample_rate_hz, self.rpm)

