# 🔌 AuraSense — Módulo ESP32 CSI (Futuro)

Este módulo é o **upgrade de hardware** do projeto. Quando ativado, eleva a qualidade do sinal de 1 valor (RSSI) para 52 subportadoras complexas (CSI), aumentando dramaticamente a capacidade de detecção.

---

## O que você vai precisar

| Item | Quantidade | Custo estimado |
|------|-----------|---------------|
| ESP32 (qualquer modelo — WROOM, WROVER, DevKit) | 2× | ~R$35-50 cada |
| Cabo USB-A para Micro-USB ou USB-C | 2× | já deve ter |
| PC com Python e porta USB | 1× | já tem |

**Total: ~R$70-100**

---

## Arquitetura do sistema

```
[ESP32 #1 — Transmissor TX]
    └── Envia pacotes WiFi continuamente na frequência 2.4GHz
    └── Gravado com firmware: firmware/tx/csi_transmitter.ino

[Ambiente com pessoas / objetos em movimento]
    └── Corpos absorvem, refletem e difratam os pacotes

[ESP32 #2 — Receptor RX]  ← USB → [PC]
    └── Recebe os pacotes e extrai CSI (amplitude + fase por subportadora)
    └── Envia dados via Serial USB para Python
    └── Gravado com firmware: firmware/rx/csi_receiver.ino

[Python — bridge/serial_bridge.py]
    └── Lê Serial → ESP32CSICollector → mesmo pipeline de antes
```

---

## Como ativar este módulo

### Passo 1 — Instalar Arduino IDE e dependências

```
1. Arduino IDE 2.x: https://www.arduino.cc/en/software
2. Adicionar suporte ao ESP32:
   File → Preferences → Additional boards:
   https://raw.githubusercontent.com/espressif/arduino-esp32/gh-pages/package_esp32_index.json
3. Tools → Board → Boards Manager → instalar "esp32 by Espressif"
```

### Passo 2 — Instalar ESP32 CSI Toolkit

```bash
# No diretório de libraries do Arduino
git clone https://github.com/ESP32-Musings/ESP32-CSI-Tool
```

### Passo 3 — Gravar firmware

```
1. Abra firmware/tx/csi_transmitter.ino no Arduino IDE
2. Conecte ESP32 #1, selecione a porta e a placa correta
3. Upload
4. Repita com firmware/rx/csi_receiver.ino no ESP32 #2
```

### Passo 4 — Instalar pyserial

```bash
pip install pyserial
```

### Passo 5 — Trocar a fonte de dados no notebook

```python
# No notebook 04_inferencia_realtime.ipynb, substitua:
from src.collection.rssi_scanner import RSSIScanner
scanner = RSSIScanner()

# Por:
from src.collection.esp32_collector import ESP32CSICollector
scanner = ESP32CSICollector()   # autodetecta a porta USB

# Fim. Todo o resto do pipeline (filtros, features, ML) funciona igual.
```

---

## O que muda com CSI vs RSSI

| Capacidade | RSSI | CSI ESP32 |
|-----------|------|-----------|
| Detecção de movimento grosseiro | ⚠️ | ✅ |
| Detecção de presença parada | ❌ | ✅ |
| Detecção de respiração | ❌ | ✅ |
| Classificação de atividade | ❌ | ✅ |
| Estimativa de distância | ❌ | ⚠️ |
| Custo de hardware | ~R$0 | ~R$100 |

---

## Referências técnicas

- **ESP32 CSI Toolkit** — github.com/ESP32-Musings/ESP32-CSI-Tool
- **SenseFi** — Dataset e benchmark público para WiFi Sensing
- **Artigo fundador:** "Mind the Gap: On the Relationship between WiFi Sensing and Security" (IEEE)
- **ESP32 Technical Reference Manual** — seção Channel State Information
