"""
🔌 MÓDULO FUTURO — ESP32 CSI Collector
=======================================

Este módulo será ativado quando os ESP32 estiverem disponíveis.
Toda a interface já está definida — basta plugar o hardware.

Hardware necessário:
  - 2× ESP32 (qualquer modelo com antena WiFi)
  - Cabo USB para cada um
  - Firmware: esp32_module/firmware/tx/ e rx/

Como ativar:
  1. Grave o firmware TX no primeiro ESP32
  2. Grave o firmware RX no segundo ESP32
  3. Substitua RSSIScanner por ESP32CSICollector no notebook
  4. O pipeline downstream (filtros, features, ML) não muda nada

O que muda na qualidade:
  - RSSI: 1 valor por sample
  - CSI ESP32: 52 subportadoras × (amplitude + fase) por sample
  - Resolução ~52× maior → detecção de presença, respiração, atividade
"""

import time
import numpy as np
from typing import Optional

from .base_collector import DataSource, SignalSample

# Importação opcional — não quebra o projeto se pyserial não estiver instalado
try:
    import serial
    import serial.tools.list_ports
    SERIAL_AVAILABLE = True
except ImportError:
    SERIAL_AVAILABLE = False


class ESP32CSICollector(DataSource):
    """
    Coleta CSI via serial do ESP32 receptor.

    O ESP32 envia linhas CSV no formato:
        timestamp,subcarrier_0_amp,subcarrier_0_phase,...,subcarrier_51_amp,subcarrier_51_phase

    Status: MÓDULO FUTURO — não instanciável até o hardware estar disponível.
    """

    N_SUBCARRIERS = 52

    def __init__(self, port: Optional[str] = None, baudrate: int = 115200):
        self.port = port or self._autodetect_port()
        self.baudrate = baudrate
        self._serial: Optional["serial.Serial"] = None

    def is_available(self) -> bool:
        if not SERIAL_AVAILABLE:
            print("[ESP32CSICollector] pyserial não instalado. Execute: pip install pyserial")
            return False
        if not self.port:
            print("[ESP32CSICollector] Nenhuma porta serial detectada. Conecte o ESP32.")
            return False
        return True

    def start(self):
        if not self.is_available():
            raise RuntimeError("ESP32 não disponível. Ver docstring deste módulo.")
        self._serial = serial.Serial(self.port, self.baudrate, timeout=1)
        # Aguarda o ESP32 inicializar
        time.sleep(2)
        self._serial.flushInput()

    def read_sample(self) -> SignalSample:
        line = self._serial.readline().decode("utf-8", errors="ignore").strip()
        values = self._parse_csi_line(line)
        return SignalSample(
            timestamp=time.time(),
            values=values,
            source="csi_esp32",
        )

    def stop(self):
        if self._serial and self._serial.is_open:
            self._serial.close()

    def _parse_csi_line(self, line: str) -> np.ndarray:
        """
        Parse da linha CSV enviada pelo ESP32.
        Retorna array (N_SUBCARRIERS, 2): coluna 0 = amplitude, coluna 1 = fase.
        """
        try:
            parts = [float(x) for x in line.split(",")]
            # Remove timestamp inicial se presente
            if len(parts) == self.N_SUBCARRIERS * 2 + 1:
                parts = parts[1:]
            arr = np.array(parts, dtype=np.float32).reshape(self.N_SUBCARRIERS, 2)
            return arr
        except Exception:
            # Sample inválido: retorna zeros
            return np.zeros((self.N_SUBCARRIERS, 2), dtype=np.float32)

    @staticmethod
    def _autodetect_port() -> Optional[str]:
        if not SERIAL_AVAILABLE:
            return None
        ports = list(serial.tools.list_ports.comports())
        for p in ports:
            if "CP210" in p.description or "CH340" in p.description or "FTDI" in p.description:
                return p.device
        return ports[0].device if ports else None
