"""Rotating machinery formulae (standard rolling-element bearing kinematics)."""
from __future__ import annotations
import math


def bearing_frequencies(rpm: float, balls: int, ball_diameter_mm: float,
                        pitch_diameter_mm: float, contact_angle_deg: float = 0.0) -> dict[str, float]:
    """Return FTF, BPFO, BPFI and BSF in Hz for a fixed outer race."""
    if balls <= 0 or ball_diameter_mm <= 0 or pitch_diameter_mm <= 0:
        raise ValueError("Bearing dimensions and ball count must be positive.")
    fr = rpm / 60.0
    ratio = (ball_diameter_mm / pitch_diameter_mm) * math.cos(math.radians(contact_angle_deg))
    return {"FTF": 0.5 * fr * (1 - ratio), "BPFO": balls/2 * fr * (1 - ratio),
            "BPFI": balls/2 * fr * (1 + ratio), "BSF": pitch_diameter_mm/(2*ball_diameter_mm) * fr * (1-ratio**2)}

