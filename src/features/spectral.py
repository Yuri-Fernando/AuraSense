"""
Features espectrais via FFT.

Por que espectro importa:
  Respiração humana em repouso: 0.1–0.5 Hz
  Movimentos leves (fidgeting): 0.5–2 Hz
  Caminhada: 1–3 Hz
  Ruído elétrico/interferência: acima de 5 Hz

Analisando quais bandas têm energia, o modelo distingue
"alguém respirando parado" de "ambiente vazio".
"""

import numpy as np
from typing import Dict, Optional


def extract_spectral(window: np.ndarray, fs_hz: float = 10.0) -> Dict[str, float]:
    """
    Extrai features espectrais de uma janela de sinal 1D.

    Args:
        window: Array 1D.
        fs_hz: Taxa de amostragem do sinal em Hz.

    Returns:
        Dicionário com features espectrais.
    """
    n = len(window)
    fft_vals = np.abs(np.fft.rfft(window - np.mean(window)))
    freqs = np.fft.rfftfreq(n, d=1.0 / fs_hz)

    total_energy = np.sum(fft_vals ** 2) + 1e-10

    # Energia por banda de frequência
    bands = {
        "breath":    (0.1, 0.5),
        "micro_mov": (0.5, 2.0),
        "walk":      (2.0, 5.0),
        "noise":     (5.0, fs_hz / 2),
    }

    features: Dict[str, float] = {}
    for name, (low, high) in bands.items():
        mask = (freqs >= low) & (freqs < high)
        energy = float(np.sum(fft_vals[mask] ** 2))
        features[f"energy_{name}"] = energy
        features[f"ratio_{name}"] = energy / total_energy

    # Frequência dominante
    if len(fft_vals) > 0:
        dominant_idx = np.argmax(fft_vals)
        features["dominant_freq"] = float(freqs[dominant_idx]) if dominant_idx < len(freqs) else 0.0
        features["dominant_amp"] = float(fft_vals[dominant_idx])
    else:
        features["dominant_freq"] = 0.0
        features["dominant_amp"] = 0.0

    features["spectral_entropy"] = float(_spectral_entropy(fft_vals))
    features["total_energy"] = float(total_energy)

    return features


def _spectral_entropy(fft_vals: np.ndarray) -> float:
    """Entropia do espectro — alta em sinal ruidoso, baixa em sinal periódico."""
    power = fft_vals ** 2
    total = np.sum(power) + 1e-10
    p = power / total
    p = p[p > 0]
    return float(-np.sum(p * np.log2(p)))
