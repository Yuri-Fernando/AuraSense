"""
Limpeza de sinal bruto.

Operações:
  - Remove NaN e infinitos
  - Detecta e substitui outliers via IQR
  - Normalização min-max ou z-score
"""

import numpy as np
import pandas as pd
from typing import Literal


def clean_signal(
    signal: np.ndarray,
    method: Literal["iqr", "zscore"] = "iqr",
    normalize: bool = True,
) -> np.ndarray:
    """
    Limpa um sinal 1D removendo outliers e normalizando.

    Args:
        signal: Array 1D com valores de RSSI ou amplitude CSI.
        method: "iqr" usa intervalo interquartil; "zscore" usa desvio padrão.
        normalize: Se True, normaliza para [0, 1].

    Returns:
        Array limpo e opcionalmente normalizado.
    """
    s = signal.copy().astype(np.float64)

    # Remove NaN e inf
    s = np.where(np.isfinite(s), s, np.nan)

    # Substitui outliers por interpolação linear
    if method == "iqr":
        q1, q3 = np.nanpercentile(s, [25, 75])
        iqr = q3 - q1
        lower, upper = q1 - 1.5 * iqr, q3 + 1.5 * iqr
        mask = (s < lower) | (s > upper) | np.isnan(s)
    else:  # zscore
        mean, std = np.nanmean(s), np.nanstd(s)
        mask = (np.abs(s - mean) > 3 * std) | np.isnan(s)

    # Interpola nos pontos mascarados
    indices = np.arange(len(s))
    valid = ~mask
    if valid.sum() > 1:
        s[mask] = np.interp(indices[mask], indices[valid], s[valid])
    else:
        s[mask] = np.nanmean(s)

    if normalize:
        s_min, s_max = s.min(), s.max()
        if s_max > s_min:
            s = (s - s_min) / (s_max - s_min)

    return s.astype(np.float32)


def clean_dataframe(df: pd.DataFrame, value_cols: list, **kwargs) -> pd.DataFrame:
    """Aplica clean_signal em múltiplas colunas de um DataFrame."""
    df = df.copy()
    for col in value_cols:
        df[col] = clean_signal(df[col].values, **kwargs)
    return df
