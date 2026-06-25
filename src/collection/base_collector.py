"""
Interface abstrata para fontes de dados do AuraSense.

Qualquer fonte de sinal (RSSI, CSI via ESP32, Intel 5300, etc.) deve implementar
esta interface. O pipeline de ML downstream não sabe qual fonte está ativa.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import List, Optional
import time
import numpy as np


@dataclass
class SignalSample:
    """Um sample de sinal capturado em um instante de tempo."""
    timestamp: float
    values: np.ndarray          # RSSI: shape (1,) | CSI: shape (subcarriers, 2)
    source: str                 # "rssi" | "csi_esp32" | "csi_intel"
    label: Optional[str] = None # "empty" | "person" | "movement" | None

    def to_dict(self) -> dict:
        return {
            "timestamp": self.timestamp,
            "values": self.values.tolist(),
            "source": self.source,
            "label": self.label,
        }


@dataclass
class CollectionSession:
    """Sessão de coleta com metadados e lista de samples."""
    session_id: str
    source: str
    started_at: float = field(default_factory=time.time)
    samples: List[SignalSample] = field(default_factory=list)
    label: Optional[str] = None

    def add(self, sample: SignalSample):
        self.samples.append(sample)

    def to_dataframe(self):
        import pandas as pd
        rows = []
        for s in self.samples:
            row = {"timestamp": s.timestamp, "label": s.label, "source": s.source}
            if s.values.ndim == 1:
                for i, v in enumerate(s.values):
                    row[f"val_{i}"] = v
            rows.append(row)
        return pd.DataFrame(rows)


class DataSource(ABC):
    """Interface base para qualquer coletor de sinal WiFi."""

    @abstractmethod
    def is_available(self) -> bool:
        """Verifica se a fonte de dados está disponível no sistema atual."""
        ...

    @abstractmethod
    def start(self):
        """Inicializa conexão / abre socket / configura interface."""
        ...

    @abstractmethod
    def read_sample(self) -> SignalSample:
        """Lê e retorna exatamente um sample de sinal."""
        ...

    @abstractmethod
    def stop(self):
        """Fecha conexão e libera recursos."""
        ...

    def collect(
        self,
        duration_seconds: float,
        label: Optional[str] = None,
        session_id: Optional[str] = None,
    ) -> CollectionSession:
        """
        Coleta samples por `duration_seconds` segundos.
        Retorna uma CollectionSession com todos os samples e metadados.
        """
        sid = session_id or f"session_{int(time.time())}"
        session = CollectionSession(session_id=sid, source=self.__class__.__name__, label=label)

        self.start()
        end_time = time.time() + duration_seconds
        try:
            while time.time() < end_time:
                sample = self.read_sample()
                sample.label = label
                session.add(sample)
        finally:
            self.stop()

        return session
