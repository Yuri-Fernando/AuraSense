"""
Janelamento deslizante (sliding window) para preparar dados para ML.

Por que janelas:
  O ML precisa de vetores de tamanho fixo. Uma janela de N samples consecutivos
  captura o contexto temporal necessário para distinguir "pessoa parada" de
  "ambiente vazio" (o RSSI de uma pessoa parada ainda oscila levemente).
"""

import numpy as np
from typing import Optional, Tuple


def sliding_windows(
    signal: np.ndarray,
    window_size: int = 50,
    step: int = 10,
    labels: Optional[np.ndarray] = None,
) -> Tuple[np.ndarray, Optional[np.ndarray]]:
    """
    Gera janelas deslizantes de um sinal 1D.

    Args:
        signal: Sinal 1D de comprimento N.
        window_size: Número de samples por janela.
        step: Passo entre janelas (overlap = window_size - step).
        labels: Array de labels por sample (opcional). A label da janela
                será a moda dos labels da janela.

    Returns:
        Tuple (X, y):
          X: shape (n_windows, window_size)
          y: shape (n_windows,) ou None
    """
    n = len(signal)
    starts = range(0, n - window_size + 1, step)

    X = np.array([signal[i:i + window_size] for i in starts], dtype=np.float32)

    y = None
    if labels is not None:
        from scipy import stats
        y = np.array([
            stats.mode(labels[i:i + window_size], keepdims=True).mode[0]
            for i in starts
        ])

    return X, y


def windows_from_dataframe(df, value_col: str, label_col: Optional[str] = None, **kwargs):
    """Atalho: aplica sliding_windows em uma coluna de DataFrame."""
    signal = df[value_col].values
    labels = df[label_col].values if label_col else None
    return sliding_windows(signal, labels=labels, **kwargs)
