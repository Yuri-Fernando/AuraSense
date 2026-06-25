"""
Detector baseline por threshold de variância.

Por que existe:
  Antes de qualquer ML, é importante provar que o sinal tem informação.
  Um detector simples por variância já funciona para movimento óbvio.
  Se o baseline falhar, o problema é nos dados, não no modelo.

Uso:
    detector = ThresholdDetector(variance_threshold=0.002)
    detector.calibrate(empty_signal)
    label = detector.predict(window)
"""

import numpy as np
from typing import Optional


class ThresholdDetector:
    """
    Detecta presença se a variância local supera um limiar.
    Limiar pode ser fixo ou calibrado automaticamente a partir do ambiente vazio.
    """

    def __init__(self, variance_threshold: Optional[float] = None, multiplier: float = 3.0):
        self.variance_threshold = variance_threshold
        self.multiplier = multiplier  # threshold = multiplier × variância do ambiente vazio
        self._baseline_variance: Optional[float] = None

    def calibrate(self, empty_signal: np.ndarray):
        """
        Calibra o threshold a partir de um sinal coletado com o ambiente vazio.
        Chame isso antes de usar predict().
        """
        self._baseline_variance = float(np.var(empty_signal))
        if self.variance_threshold is None:
            self.variance_threshold = self._baseline_variance * self.multiplier
        print(f"[ThresholdDetector] Variância base: {self._baseline_variance:.6f}")
        print(f"[ThresholdDetector] Threshold definido: {self.variance_threshold:.6f}")

    def predict(self, window: np.ndarray) -> str:
        """Retorna 'person' ou 'empty'."""
        if self.variance_threshold is None:
            raise RuntimeError("Chame calibrate() antes de predict().")
        var = float(np.var(window))
        return "person" if var > self.variance_threshold else "empty"

    def predict_proba(self, window: np.ndarray) -> float:
        """Retorna probabilidade [0,1] de presença (variância normalizada)."""
        if self.variance_threshold is None:
            raise RuntimeError("Chame calibrate() antes de predict_proba().")
        var = float(np.var(window))
        return float(np.clip(var / (self.variance_threshold * 2), 0.0, 1.0))
