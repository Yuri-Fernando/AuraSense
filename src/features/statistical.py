"""
Features estatísticas de uma janela de sinal.

Estas são as features mais simples e muitas vezes suficientes para
detecção de presença com RSSI. Um Random Forest com apenas estas features
já atinge resultados razoáveis em dados bem coletados.
"""

import numpy as np
from scipy import stats
from typing import Dict


def extract_statistical(window: np.ndarray) -> Dict[str, float]:
    """
    Extrai features estatísticas de uma janela de sinal 1D.

    Args:
        window: Array 1D com os valores de uma janela.

    Returns:
        Dicionário com nome da feature → valor float.
    """
    return {
        "mean":        float(np.mean(window)),
        "std":         float(np.std(window)),
        "variance":    float(np.var(window)),
        "min":         float(np.min(window)),
        "max":         float(np.max(window)),
        "range":       float(np.ptp(window)),         # max - min
        "median":      float(np.median(window)),
        "q25":         float(np.percentile(window, 25)),
        "q75":         float(np.percentile(window, 75)),
        "iqr":         float(stats.iqr(window)),
        "skewness":    float(stats.skew(window)),
        "kurtosis":    float(stats.kurtosis(window)),
        "rms":         float(np.sqrt(np.mean(window ** 2))),
        "zero_crossings": float(_zero_crossings(window)),
        "mean_abs_diff":  float(np.mean(np.abs(np.diff(window)))),
    }


def _zero_crossings(window: np.ndarray) -> int:
    """Conta quantas vezes o sinal cruza zero (ou a média)."""
    centered = window - np.mean(window)
    return int(np.sum(np.diff(np.sign(centered)) != 0))
