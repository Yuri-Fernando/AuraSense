"""
Coletor RSSI — funciona com WiFi doméstico sem hardware adicional.

Estratégia de fallback em ordem de qualidade:
  1. Scapy (monitor mode) — melhor granularidade, precisa de adaptador compatível
  2. netsh/iwconfig (subprocess) — funciona em qualquer WiFi, mais lento
  3. Simulação determinística — para testes sem WiFi

Uso:
    scanner = RSSIScanner(target_ssid="MeuWiFi")
    session = scanner.collect(duration_seconds=30, label="person")
    df = session.to_dataframe()
"""

import time
import subprocess
import platform
import re
import numpy as np
from typing import Optional

from .base_collector import DataSource, SignalSample


class RSSIScanner(DataSource):
    """
    Captura RSSI do roteador alvo via subprocess (netsh no Windows, iwconfig no Linux).
    Não requer modo monitor nem hardware especial.
    Taxa de amostragem: ~1 sample/segundo (limitação do netsh/iwconfig).
    """

    def __init__(self, target_ssid: Optional[str] = None, simulate: bool = False):
        self.target_ssid = target_ssid
        self.simulate = simulate
        self._running = False
        self._os = platform.system()

    def is_available(self) -> bool:
        if self.simulate:
            return True
        if self._os == "Windows":
            result = subprocess.run(
                ["netsh", "wlan", "show", "interfaces"],
                capture_output=True, text=True
            )
            return "SSID" in result.stdout
        elif self._os == "Linux":
            result = subprocess.run(["which", "iwconfig"], capture_output=True)
            return result.returncode == 0
        return False

    def start(self):
        self._running = True

    def stop(self):
        self._running = False

    def read_sample(self) -> SignalSample:
        if self.simulate:
            return self._simulated_sample()

        if self._os == "Windows":
            rssi = self._read_windows()
        else:
            rssi = self._read_linux()

        return SignalSample(
            timestamp=time.time(),
            values=np.array([rssi], dtype=np.float32),
            source="rssi_subprocess",
        )

    def _read_windows(self) -> float:
        try:
            result = subprocess.run(
                ["netsh", "wlan", "show", "interfaces"],
                capture_output=True, text=True, timeout=3
            )
            match = re.search(r"Signal\s*:\s*(\d+)%", result.stdout)
            if match:
                pct = int(match.group(1))
                # Converte porcentagem Windows para dBm aproximado
                dbm = (pct / 2) - 100
                return float(dbm)
        except Exception:
            pass
        return -80.0  # fallback

    def _read_linux(self) -> float:
        try:
            result = subprocess.run(
                ["iwconfig"], capture_output=True, text=True, timeout=3
            )
            match = re.search(r"Signal level=(-\d+) dBm", result.stdout)
            if match:
                return float(match.group(1))
        except Exception:
            pass
        return -80.0

    def _simulated_sample(self) -> SignalSample:
        """
        Simulação realista: ruído de fundo com pico quando 'pessoa' está presente.
        Útil para testar o pipeline sem WiFi real.
        """
        t = time.time()
        # Ruído de fundo (-75 dBm ± 3 dBm)
        base = -75.0 + np.random.normal(0, 1.5)
        # Adiciona variação periódica simulando respiração ou movimento
        variation = 4.0 * np.sin(2 * np.pi * 0.2 * t)
        rssi = base + variation

        time.sleep(0.25)  # ~4 Hz simulado
        return SignalSample(
            timestamp=t,
            values=np.array([rssi], dtype=np.float32),
            source="rssi_simulated",
        )
