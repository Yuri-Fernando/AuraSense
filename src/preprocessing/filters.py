"""
Filtros digitais para sinal WiFi.

Por que filtrar:
  O sinal RSSI/CSI é contaminado por ruído de fundo (interferência de outros WiFis,
  reflexões de objetos estáticos, deriva térmica do hardware). Os filtros separam
  as variações causadas por movimento humano do ruído de fundo.

Filtros disponíveis:
  - Butterworth low-pass: atenua frequências altas (ruído elétrico)
  - Média móvel: suavização simples, boa para visualização
  - Savitzky-Golay: preserva picos melhor que média móvel
"""

import numpy as np
from scipy import signal as sp_signal
from typing import Optional


def butter_lowpass_filter(
    data: np.ndarray,
    cutoff_hz: float = 1.0,
    fs_hz: float = 10.0,
    order: int = 4,
) -> np.ndarray:
    """
    Filtro Butterworth passa-baixa.

    Args:
        data: Sinal 1D.
        cutoff_hz: Frequência de corte em Hz. Movimentos humanos ficam abaixo de 2 Hz.
        fs_hz: Taxa de amostragem do sinal em Hz.
        order: Ordem do filtro (mais alto = corte mais abrupto, mais ringing).

    Returns:
        Sinal filtrado.
    """
    nyq = fs_hz / 2.0
    normal_cutoff = cutoff_hz / nyq
    normal_cutoff = np.clip(normal_cutoff, 0.001, 0.999)
    b, a = sp_signal.butter(order, normal_cutoff, btype="low", analog=False)
    return sp_signal.filtfilt(b, a, data).astype(np.float32)


def moving_average(data: np.ndarray, window: int = 5) -> np.ndarray:
    """
    Média móvel simples.
    Boa para visualização inicial. Introduz delay de window/2 samples.
    """
    kernel = np.ones(window) / window
    padded = np.pad(data, (window // 2, window // 2), mode="edge")
    return np.convolve(padded, kernel, mode="valid").astype(np.float32)


def savitzky_golay(data: np.ndarray, window: int = 11, poly: int = 3) -> np.ndarray:
    """
    Filtro Savitzky-Golay.
    Preserva picos e vales melhor que a média móvel.
    Ideal para quando a forma do sinal importa (detecção de eventos).
    """
    window = window if window % 2 == 1 else window + 1
    return sp_signal.savgol_filter(data, window, poly).astype(np.float32)


def variance_filter(data: np.ndarray, window: int = 10) -> np.ndarray:
    """
    Variância local em janela deslizante.
    Detecta regiões de alta variação (candidatas a movimento).
    """
    result = np.zeros_like(data, dtype=np.float32)
    half = window // 2
    for i in range(len(data)):
        start = max(0, i - half)
        end = min(len(data), i + half)
        result[i] = np.var(data[start:end])
    return result
