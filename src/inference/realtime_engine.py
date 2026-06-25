"""
Engine de inferência em tempo real.

Loop contínuo:
  coleta sample → adiciona ao buffer → quando buffer cheio, extrai features
  → classifica → exibe resultado → desliza o buffer

Funciona com qualquer DataSource (RSSI agora, ESP32 depois).
"""

import time
import numpy as np
from collections import deque
from typing import Callable, Optional

from src.collection.base_collector import DataSource
from src.preprocessing.filters import butter_lowpass_filter
from src.preprocessing.cleaner import clean_signal
from src.features.pipeline import extract_all
from src.models.classical import PresenceClassifier


class RealtimeEngine:
    """
    Lê amostras do DataSource em loop e classifica em tempo real.

    Args:
        source: Qualquer DataSource (RSSIScanner, ESP32CSICollector, etc.)
        classifier: Modelo treinado (PresenceClassifier)
        window_size: Tamanho do buffer de inferência em samples
        fs_hz: Taxa de amostragem esperada
        on_prediction: Callback chamado a cada predição (label, proba)
    """

    def __init__(
        self,
        source: DataSource,
        classifier: PresenceClassifier,
        window_size: int = 50,
        fs_hz: float = 10.0,
        on_prediction: Optional[Callable[[str, float], None]] = None,
    ):
        self.source = source
        self.classifier = classifier
        self.window_size = window_size
        self.fs_hz = fs_hz
        self.on_prediction = on_prediction or self._default_print
        self._buffer: deque = deque(maxlen=window_size)
        self._running = False

    def run(self, duration_seconds: Optional[float] = None):
        """
        Inicia o loop de inferência.

        Args:
            duration_seconds: Se None, roda até Ctrl+C.
        """
        self.source.start()
        self._running = True
        start = time.time()

        print("[RealtimeEngine] Iniciando. Pressione Ctrl+C para parar.")
        try:
            while self._running:
                if duration_seconds and (time.time() - start) > duration_seconds:
                    break

                sample = self.source.read_sample()

                # Para RSSI: val_0. Para CSI: amplitude média das subportadoras.
                if sample.values.ndim == 1:
                    val = float(sample.values[0])
                else:
                    val = float(np.mean(sample.values[:, 0]))

                self._buffer.append(val)

                if len(self._buffer) == self.window_size:
                    window = np.array(self._buffer, dtype=np.float32)
                    window = clean_signal(window, normalize=True)
                    window = butter_lowpass_filter(window, cutoff_hz=2.0, fs_hz=self.fs_hz)

                    features = extract_all(window, fs_hz=self.fs_hz)
                    X = np.array([list(features.values())])

                    label = self.classifier.predict(X)[0]
                    proba = self.classifier.predict_proba(X)[0].max()
                    self.on_prediction(label, proba)

        except KeyboardInterrupt:
            print("\n[RealtimeEngine] Parado pelo usuário.")
        finally:
            self.source.stop()
            self._running = False

    def stop(self):
        self._running = False

    @staticmethod
    def _default_print(label: str, proba: float):
        icon = "👤" if label == "person" else "🔲"
        bar = "█" * int(proba * 20)
        print(f"\r{icon} {label:10s}  [{bar:<20s}] {proba:.0%}", end="", flush=True)
