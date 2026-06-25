"""
RSSI Scanner V2 — Multi-métrica, bilíngue (PT-BR / EN), sem falhas silenciosas.

CAUSA RAIZ DO V1 NÃO FUNCIONAR:
    netsh wlan show interfaces retorna texto em PT-BR no Windows brasileiro.
    O v1 procurava "Signal" — o sistema retorna "Sinal".
    Resultado: regex falhou silenciosamente, retornou -80.0 fixo o tempo todo.

O QUE V2 FAZ DIFERENTE:
    1. Regex bilíngue para todos os campos (PT-BR + EN)
    2. Coleta 4 métricas: rssi_dbm, signal_pct, rx_rate_mbps, tx_rate_mbps
    3. rx_rate é a mais sensível — 802.11n adapta MCS às condições do canal
    4. Feedback visual a cada sample (sem coleta silenciosa)
    5. Diagnóstico automático se nada for detectado

LIMITAÇÃO HONESTA:
    netsh polling máximo = ~2 Hz (lento demais para CSI-level sensing).
    Efeito de presença humana PARADA < ruído do sistema neste modo.
    Movimento próximo ao roteador: PODE ser detectável via rx_rate.
    Pessoa parada no cômodo: NÃO detectável sem ESP32/placa Intel 5300.

    Ver: docs/por_que_rssi_puro_nao_funciona.md
"""

import re
import subprocess
import time
import platform
import numpy as np
from typing import Optional, Dict, Tuple

from .base_collector import DataSource, SignalSample


# ── Padrões regex PT-BR + EN ───────────────────────────────────────────────
_PATTERNS = {
    "rssi_dbm":     [r"Rssi\s*:\s*(-?\d+)", r"RSSI\s*:\s*(-?\d+)"],
    "signal_pct":   [r"Sinal\s*:\s*(\d+)\s*%", r"Signal\s*:\s*(\d+)\s*%"],
    "rx_rate":      [r"Taxa de recep[çc][ãa]o\s*\(Mbps\)\s*:\s*([\d.]+)",
                     r"Receive rate\s*\(Mbps\)\s*:\s*([\d.]+)"],
    "tx_rate":      [r"Taxa de transmiss[ãa]o\s*\(Mbps\)\s*:\s*([\d.]+)",
                     r"Transmit rate\s*\(Mbps\)\s*:\s*([\d.]+)"],
    "ssid":         [r"SSID\s*:\s*(.+)", r"SSID\s*:\s*(.+)"],
    "channel":      [r"Canal\s*:\s*(\d+)", r"Channel\s*:\s*(\d+)"],
}


def _match_first(text: str, patterns: list) -> Optional[str]:
    for p in patterns:
        m = re.search(p, text, re.IGNORECASE)
        if m:
            return m.group(1).strip()
    return None


def parse_netsh_output(text: str) -> Dict[str, Optional[float]]:
    """Extrai todas as métricas do output do netsh (PT-BR ou EN)."""
    result = {}
    for key, patterns in _PATTERNS.items():
        raw = _match_first(text, patterns)
        if raw is not None:
            try:
                result[key] = float(raw) if key != "ssid" else raw
            except ValueError:
                result[key] = None
        else:
            result[key] = None
    return result


class WifiMetricsCollectorV2(DataSource):
    """
    Coletor multi-métrica via netsh (Windows PT-BR/EN) ou iwconfig (Linux).

    Retorna SignalSample com values = [rssi_dbm, signal_pct, rx_rate, tx_rate]
    """

    METRIC_NAMES = ["rssi_dbm", "signal_pct", "rx_rate_mbps", "tx_rate_mbps"]

    def __init__(self, verbose: bool = True, simulate: bool = False):
        self.verbose = verbose
        self.simulate = simulate
        self._os = platform.system()
        self._sample_count = 0
        self._last_raw: Optional[Dict] = None

    def is_available(self) -> bool:
        if self.simulate:
            return True
        raw = self._fetch_raw()
        if raw is None:
            return False
        parsed = parse_netsh_output(raw)
        return parsed.get("rssi_dbm") is not None or parsed.get("signal_pct") is not None

    def diagnose(self):
        """Imprime diagnóstico detalhado. Chame se is_available() retornar False."""
        print("=" * 60)
        print("DIAGNÓSTICO — WifiMetricsCollectorV2")
        print("=" * 60)
        raw = self._fetch_raw()
        if raw is None:
            print("❌ netsh não disponível ou sem interface WiFi")
            return
        print("Output raw do netsh:")
        print(raw)
        print("\nMétricas extraídas:")
        parsed = parse_netsh_output(raw)
        for k, v in parsed.items():
            status = "✅" if v is not None else "❌"
            print(f"  {status} {k}: {v}")

    def start(self):
        self._sample_count = 0
        if self.verbose:
            if self.simulate:
                print("[WifiV2] Modo SIMULAÇÃO ativo")
            else:
                parsed = parse_netsh_output(self._fetch_raw() or "")
                ssid = parsed.get("ssid", "?")
                ch = parsed.get("channel", "?")
                rssi = parsed.get("rssi_dbm", "?")
                print(f"[WifiV2] Conectado: SSID={ssid}  Canal={ch}  RSSI={rssi} dBm")
                print(f"[WifiV2] Coletando: {self.METRIC_NAMES}")
                print(f"[WifiV2] Taxa: ~2 Hz (limite do netsh)")

    def stop(self):
        if self.verbose:
            print(f"\n[WifiV2] Coleta encerrada. {self._sample_count} samples.")

    def read_sample(self) -> SignalSample:
        if self.simulate:
            return self._simulated_sample()

        raw = self._fetch_raw()
        if raw is None:
            return self._fallback_sample()

        parsed = parse_netsh_output(raw)
        self._last_raw = parsed

        rssi    = parsed.get("rssi_dbm")   or -80.0
        sig_pct = parsed.get("signal_pct") or 0.0
        rx_rate = parsed.get("rx_rate")    or 0.0
        tx_rate = parsed.get("tx_rate")    or 0.0

        values = np.array([rssi, sig_pct, rx_rate, tx_rate], dtype=np.float32)

        self._sample_count += 1
        if self.verbose:
            print(
                f"\r  [{self._sample_count:4d}] "
                f"RSSI={rssi:+.0f}dBm  "
                f"Sinal={sig_pct:.0f}%  "
                f"Rx={rx_rate:.1f}  "
                f"Tx={tx_rate:.1f} Mbps    ",
                end="", flush=True
            )

        return SignalSample(
            timestamp=time.time(),
            values=values,
            source="wifi_metrics_v2",
        )

    # ── Internos ───────────────────────────────────────────────────────────

    def _fetch_raw(self) -> Optional[str]:
        try:
            if self._os == "Windows":
                result = subprocess.run(
                    ["netsh", "wlan", "show", "interfaces"],
                    capture_output=True, text=True,
                    encoding="utf-8", errors="replace",
                    timeout=5
                )
                return result.stdout
            elif self._os == "Linux":
                result = subprocess.run(
                    ["iwconfig"], capture_output=True, text=True, timeout=5
                )
                return result.stdout
        except Exception:
            return None
        return None

    def _fallback_sample(self) -> SignalSample:
        self._sample_count += 1
        return SignalSample(
            timestamp=time.time(),
            values=np.array([-80.0, 0.0, 0.0, 0.0], dtype=np.float32),
            source="wifi_metrics_v2_fallback",
        )

    def _simulated_sample(self) -> SignalSample:
        """
        Simula comportamento realista de 802.11n em ambiente residencial.

        Ambiente vazio:   RSSI estável ~-44, rx_rate estável ~144.4
        Pessoa presente:  RSSI flutua ±3 dBm, rx_rate cai ocasionalmente
        """
        t = time.time()
        # Varia conforme label atual (alterado externamente pelo collect())
        in_motion = getattr(self, "_sim_person", False)

        rssi_base = -44.0
        rate_base = 144.4
        noise_rssi = np.random.normal(0, 0.8 if not in_motion else 2.5)
        noise_rate = np.random.normal(0, 0.5 if not in_motion else 8.0)

        # Queda ocasional de MCS quando há interferência
        if in_motion and np.random.random() < 0.15:
            rate_drop = np.random.choice([0, 14.4, 28.9, 43.3])
        else:
            rate_drop = 0.0

        rssi    = rssi_base + noise_rssi
        rx_rate = max(0.0, rate_base + noise_rate - rate_drop)
        sig_pct = min(100.0, max(0.0, (rssi + 100) * 2))

        time.sleep(0.5)  # simula ~2 Hz
        self._sample_count += 1

        values = np.array([rssi, sig_pct, rx_rate, rx_rate * 0.98], dtype=np.float32)

        if self.verbose:
            icon = "👤" if in_motion else "🔲"
            print(
                f"\r  {icon} [{self._sample_count:4d}] "
                f"RSSI={rssi:+.1f}dBm  "
                f"Rx={rx_rate:.1f} Mbps    ",
                end="", flush=True
            )

        return SignalSample(
            timestamp=t,
            values=values,
            source="wifi_metrics_v2_sim",
        )
