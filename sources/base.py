"""Common interface for vibration data sources."""
from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
import numpy as np


@dataclass(frozen=True)
class VibrationRecord:
    """A uniformly sampled, three-axis acceleration record in m/s²."""
    timestamp_s: np.ndarray
    acceleration: np.ndarray
    sample_rate_hz: float
    rpm: float


class DataSource(ABC):
    """Abstract acquisition layer, kept independent from UI and analysis."""

    @abstractmethod
    def acquire(self) -> VibrationRecord:
        """Return one vibration acquisition."""

