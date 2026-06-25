"""
Pipeline unificado de extração de features.
Combina statistical + spectral + temporal em um único vetor.
"""

import numpy as np
import pandas as pd
from typing import List, Optional

from .statistical import extract_statistical
from .spectral import extract_spectral
from .temporal import extract_temporal


def extract_all(window: np.ndarray, fs_hz: float = 10.0) -> dict:
    """Extrai todas as features de uma janela. Retorna dicionário plano."""
    feats = {}
    feats.update(extract_statistical(window))
    feats.update(extract_spectral(window, fs_hz=fs_hz))
    feats.update(extract_temporal(window))
    return feats


def windows_to_feature_matrix(
    windows: np.ndarray,
    fs_hz: float = 10.0,
    labels: Optional[np.ndarray] = None,
) -> pd.DataFrame:
    """
    Transforma um array de janelas (n_windows, window_size) em
    um DataFrame de features prontas para ML.

    Args:
        windows: shape (n_windows, window_size)
        fs_hz: taxa de amostragem
        labels: array de labels por janela (opcional)

    Returns:
        DataFrame com uma linha por janela e uma coluna por feature.
    """
    rows = []
    for w in windows:
        rows.append(extract_all(w, fs_hz=fs_hz))

    df = pd.DataFrame(rows)

    if labels is not None:
        df["label"] = labels

    return df
