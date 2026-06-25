"""
Bridge Serial ESP32 → Python

Utilitário standalone para testar a comunicação com o ESP32
antes de usar o ESP32CSICollector nos notebooks.

Uso:
    python esp32_module/bridge/serial_bridge.py --port COM3 --duration 10

O script imprime os dados CSI crus recebidos e salva em data/raw/csi_raw.csv
"""

import argparse
import time
import csv
from pathlib import Path

try:
    import serial
    import serial.tools.list_ports
except ImportError:
    print("ERRO: pyserial não instalado. Execute: pip install pyserial")
    exit(1)


def list_ports():
    ports = list(serial.tools.list_ports.comports())
    if not ports:
        print("Nenhuma porta serial detectada.")
        return
    print("Portas disponíveis:")
    for p in ports:
        print(f"  {p.device} — {p.description}")


def bridge(port: str, baudrate: int = 115200, duration: float = 30.0, output_path: str = None):
    output = Path(output_path) if output_path else Path("data/raw/csi_raw.csv")
    output.parent.mkdir(parents=True, exist_ok=True)

    print(f"[Bridge] Conectando em {port} @ {baudrate} baud...")
    with serial.Serial(port, baudrate, timeout=1) as ser:
        time.sleep(2)
        ser.flushInput()
        print(f"[Bridge] Conectado. Coletando por {duration}s...")
        print(f"[Bridge] Salvando em {output}")

        samples = 0
        start = time.time()
        with open(output, "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["timestamp_pc"] + [f"val_{i}" for i in range(200)])

            while time.time() - start < duration:
                line = ser.readline().decode("utf-8", errors="ignore").strip()
                if not line:
                    continue
                parts = line.split(",")
                if len(parts) > 2:
                    writer.writerow([time.time()] + parts)
                    samples += 1
                    print(f"\r[Bridge] {samples} samples recebidos", end="", flush=True)

    print(f"\n[Bridge] Concluído. {samples} samples salvos em {output}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="AuraSense Serial Bridge")
    parser.add_argument("--port", help="Porta serial (ex: COM3 ou /dev/ttyUSB0)")
    parser.add_argument("--baudrate", type=int, default=115200)
    parser.add_argument("--duration", type=float, default=30.0)
    parser.add_argument("--output", default=None)
    parser.add_argument("--list-ports", action="store_true")
    args = parser.parse_args()

    if args.list_ports:
        list_ports()
    elif args.port:
        bridge(args.port, args.baudrate, args.duration, args.output)
    else:
        list_ports()
        print("\nUso: python serial_bridge.py --port COM3 --duration 30")
