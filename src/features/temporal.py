"""
Features temporais e de autocorrelação.

A autocorrelação captura periodicidade: respiração produz um padrão
regular que aparece como pico de autocorrelação. Movimento aleatório
tem autocorrelação baixa.
"""

import numpy as np
from typing import Dict


def extract_temporal(window: np.ndarray) -> Dict[str, float]:
    """
    Extrai features temporais de uma janela de sinal 1D.

    Args:
        window: Array 1D.

    Returns:
        Dicionário com features temporais.
    """
    features: Dict[str, float] = {}

    # Derivada (taxa de variação)
    diff1 = np.diff(window)
    diff2 = np.diff(diff1)

    features["diff_mean"] = float(np.mean(np.abs(diff1)))
    features["diff_std"] = float(np.std(diff1))
    features["diff2_mean"] = float(np.mean(np.abs(diff2)))

    # Autocorrelação nos lags 1, 5, 10
    for lag in [1, 5, 10]:
        if lag < len(window):
            corr = np.corrcoef(window[:-lag], window[lag:])[0, 1]
            features[f"autocorr_lag{lag}"] = float(corr) if np.isfinite(corr) else 0.0

    # Mobilidade de Hjorth — mede complexidade do sinal
    features["hjorth_activity"] = float(np.var(window))
    if np.var(window) > 0:
        features["hjorth_mobility"] = float(np.sqrt(np.var(diff1) / np.var(window)))
    else:
        features["hjorth_mobility"] = 0.0

    # Proporção do tempo acima da mediana
    median = np.median(window)
    features["above_median_ratio"] = float(np.mean(window > median))

    return features
