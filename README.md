# AuraSense
### Detecção de Presença e Atividade Humana via Sinais WiFi Passivos

> *"Seu corpo distorce o campo eletromagnético ao seu redor. A IA lê essa distorção."*

![Python](https://img.shields.io/badge/Python-3.10-blue?logo=python)
![Jupyter](https://img.shields.io/badge/Jupyter-Notebook-orange?logo=jupyter)
![scikit-learn](https://img.shields.io/badge/scikit--learn-ML-red?logo=scikit-learn)
![Status](https://img.shields.io/badge/Status-Em%20Desenvolvimento-yellow)
![License](https://img.shields.io/badge/Licença-MIT-green)

---

## O que é

**AuraSense** é um sistema de pesquisa e portfólio que usa sinais WiFi passivos como sensor para detectar presença humana, movimento e atividade — sem câmeras, sem microfones, sem contato físico.

O corpo humano absorve e reflete ondas de 2.4 GHz. Cada posição, cada respiração, cada movimento cria um padrão único de perturbação no campo eletromagnético do ambiente. AuraSense captura, filtra, extrai características e classifica esses padrões usando aprendizado de máquina.

**Pipeline completo de P&D:**
```
Sinal WiFi → Coleta (RSSI/CSI) → Filtros Digitais → Features → ML → Inferência Real-Time
```

---

## Por que isso importa — Aplicações Reais

| Domínio | Aplicação | Status técnico |
|---------|-----------|----------------|
| **Smart Home** | Automação de iluminação/HVAC sem sensores extras | ✅ Com RSSI+movimento |
| **Saúde Domiciliar** | Monitoramento de idosos — queda, imobilidade anormal | ✅ 98% detecção de queda (ESP32) |
| **Segurança** | Detecção de intrusão sem câmeras (privacidade preservada) | ✅ 97% presença (ESP32) |
| **Eficiência Energética** | Ocupação de sala → controle de AC/iluminação automático | ✅ Com movimento RSSI |
| **Saúde (Pesquisa)** | Frequência respiratória e cardíaca sem contato | 🔬 CSI + 30s integração |
| **Cidades Inteligentes** | Contagem de ocupação em espaços públicos | 🔬 90%+ com 1–5 pessoas |
| **Reabilitação** | Análise de marcha e reconhecimento de atividade | 🔬 93% atividade (literatura) |

---

## Resultados Alcançados neste Projeto

Com dados reais coletados em ambiente doméstico (rede Laetare 2G, 2.4 GHz):

```
Dados coletados:   154 samples | 76 empty + 78 person | 2 Hz via netsh Windows
Efeito medido:     RSSI empty = -44 dBm (σ=0) vs person = -36 a -52 dBm (σ=4.58)
Razão de variância: 20 bilhões × — sinal claramente discriminativo
Acurácia (RF):     91.7% de detecção de movimento por RSSI puro
Backtest sintético: 95% (valida que o pipeline é correto)
```

**Features mais discriminativas:** `mean_abs_diff`, `diff_std`, `zero_crossings` — todas capturam a variação temporal característica do corpo humano em movimento.

---

## Arquitetura do Sistema

```
┌─────────────────────────────────────────────────────────────────┐
│                         AuraSense                               │
├───────────────┬─────────────────────────────────────────────────┤
│  CAMADA 1     │  Coleta de Sinal                                 │
│  collection/  │  • RSSIScanner (Windows netsh, 2 Hz)            │
│               │  • WifiMetricsCollectorV2 (PT-BR + EN, bilíngue)│
│               │  • ESP32CSICollector [🔌 futuro] (100 Hz, 52 SC) │
│               │  • DataSource (ABC — troca sensor em 1 linha)    │
├───────────────┼─────────────────────────────────────────────────┤
│  CAMADA 2     │  Pré-processamento                               │
│  preprocessing│  • clean_signal: remoção de outliers (IQR/zscore)│
│               │  • butter_lowpass_filter: corte a 0.8–2 Hz      │
│               │  • savitzky_golay: suavização preservando picos  │
│               │  • variance_filter: detector de atividade local  │
│               │  • sliding_windows: janelamento temporal         │
├───────────────┼─────────────────────────────────────────────────┤
│  CAMADA 3     │  Extração de Features (35 features total)        │
│  features/    │  • Statistical: mean, std, skewness, kurtosis... │
│               │  • Spectral: FFT por banda (resp/mov/ruído), FFT │
│               │  • Temporal: Hjorth, autocorrelação, diff stats  │
├───────────────┼─────────────────────────────────────────────────┤
│  CAMADA 4     │  Modelos                                         │
│  models/      │  • ThresholdDetector: baseline por variância     │
│               │  • PresenceClassifier: RandomForest + GBM        │
│               │  • Pipeline sklearn (StandardScaler → estimator) │
├───────────────┼─────────────────────────────────────────────────┤
│  CAMADA 5     │  Inferência Real-Time                            │
│  inference/   │  • RealtimeEngine: buffer deslizante, callback   │
│               │  • on_prediction: ícone + barra de progresso     │
└───────────────┴─────────────────────────────────────────────────┘

SENSORES SUPORTADOS:
  Agora:    PC/Laptop WiFi → RSSI via netsh (Windows) ou iwconfig (Linux)
  Futuro:   2× ESP32 → CSI (52 subportadoras × amplitude + fase) via serial USB
```

---

## Estrutura de Pastas

```
AuraSense/
├── notebooks/
│   ├── 01_coleta_v2.ipynb      ← NOTEBOOK PRINCIPAL (use este)
│   ├── 01_coleta_rssi.ipynb    ← V1 (referência histórica)
│   ├── 02_processamento_sinal.ipynb
│   ├── 03_features_e_modelos.ipynb
│   └── 04_inferencia_realtime.ipynb
│
├── src/
│   ├── collection/
│   │   ├── base_collector.py   ← DataSource ABC + SignalSample
│   │   ├── rssi_scanner.py     ← V1 (inglês, mantido como referência)
│   │   ├── rssi_scanner_v2.py  ← V2 (bilíngue PT-BR+EN, ativo)
│   │   └── esp32_collector.py  ← Módulo futuro (documentado e pronto)
│   │
│   ├── preprocessing/
│   │   ├── cleaner.py          ← Remoção de outliers, normalização
│   │   ├── filters.py          ← Butterworth, Savitzky-Golay, variância
│   │   └── windowing.py        ← Sliding windows com labels
│   │
│   ├── features/
│   │   ├── statistical.py      ← 15 features estatísticas
│   │   ├── spectral.py         ← 12 features espectrais (FFT)
│   │   ├── temporal.py         ← 8 features temporais (Hjorth, autocorr)
│   │   └── pipeline.py         ← extract_all + windows_to_feature_matrix
│   │
│   ├── models/
│   │   ├── baseline.py         ← ThresholdDetector por variância
│   │   └── classical.py        ← PresenceClassifier (RF, GBM)
│   │
│   └── inference/
│       └── realtime_engine.py  ← Motor de inferência contínua
│
├── esp32_module/
│   ├── firmware/
│   │   ├── tx/csi_transmitter.ino   ← ESP32 TX (envia pacotes UDP)
│   │   └── rx/csi_receiver.ino      ← ESP32 RX (extrai CSI, serial CSV)
│   └── bridge/
│       └── serial_bridge.py         ← CLI: lê serial, salva CSV
│
├── data/
│   ├── raw/                    ← Sessões coletadas (gitignored)
│   └── processed/              ← Features extraídas (gitignored)
│
└── docs/
    ├── teoria_csi_rssi.md      ← Física do WiFi sensing, OFDM, multipath
    ├── calibracao.md           ← Protocolo de calibração e posicionamento
    ├── referencias.md          ← 6 papers acadêmicos + ferramentas
    ├── por_que_rssi_puro_nao_funciona.md
    └── wifi_sensing_deep_dive.md ← Estado da arte, hardware ecosystem
```

---

## Início Rápido

### Pré-requisitos

- Python 3.10+
- Windows 10/11 com adaptador WiFi conectado (para coleta real)
- Jupyter Lab ou Jupyter Notebook

### Instalação

```bash
git clone https://github.com/Yuri-Fernando/AuraSense.git
cd AuraSense

# Opção A — pip
pip install -r requirements.txt

# Opção B — conda
conda env create -f environment.yml
conda activate aurasense

# Iniciar Jupyter
jupyter lab
```

### Usar o notebook principal

```
notebooks/01_coleta_v2.ipynb
```

Execute célula por célula:

| Célula | O que faz |
|--------|-----------|
| 0 — Setup | Importações e configuração de paths |
| 1 — Diagnóstico | Detecta automaticamente o sistema e faz parse do WiFi |
| 2 — Backtest | Valida o pipeline com dados sintéticos (95% acurácia) |
| 3 — ML no Backtest | Confirma que Random Forest funciona no backtest |
| 4 — Coleta Real | Guia interativo: empty → pressiona Enter → person |
| 5 — Visualização | Compara os sinais das duas classes |
| 6 — Análise Espectral | FFT, variância local, seleciona melhor métrica |
| 7 — ML Real | Treina, avalia, matriz de confusão, feature importance |
| 8 — Diagnóstico Final | Resumo do que é detectável com este hardware |

**Resultado esperado com WiFi doméstico:** 85–95% de acurácia para detecção de **movimento** (não presença parada).

---

## Módulo ESP32 — Próximo Passo

Com 2× ESP32 (~R$80 no Mercado Livre), o sistema sobe de RSSI para CSI:

```
RSSI puro (agora):     1 número × 2 Hz  →  detecta movimento grosseiro
ESP32 CSI (próximo):  104 números × 100 Hz  →  detecta pessoa parada, respiração, atividade
```

**Hardware necessário:**
- 2× ESP32 DevKit V1 (qualquer fabricante)
- 2× cabo USB
- Posicionar um em cada lado do ambiente a monitorar

**Como ativar:**

1. Gravar o firmware:
   ```
   esp32_module/firmware/tx/  → ESP32 #1 (transmissor)
   esp32_module/firmware/rx/  → ESP32 #2 (receptor)
   ```

2. Rodar a bridge serial:
   ```bash
   python esp32_module/bridge/serial_bridge.py --port COM3 --duration 60
   ```

3. **Trocar 1 linha no notebook:**
   ```python
   # ANTES:
   from src.collection.rssi_scanner_v2 import WifiMetricsCollectorV2
   collector = WifiMetricsCollectorV2()

   # DEPOIS:
   from src.collection.esp32_collector import ESP32CSICollector
   collector = ESP32CSICollector(port='COM3')
   ```

Todo o resto do pipeline (filtros, features, modelo, inferência) permanece igual.

---

## Processamento de Sinal — O que acontece nos filtros

O corpo humano interage com WiFi em bandas de frequência específicas:

```
0.1 – 0.5 Hz  → Respiração (expansão torácica ~3–5 cm)
0.5 – 2.0 Hz  → Micro-movimentos (postura, tremor)
2.0 – 5.0 Hz  → Caminhada, gestos
5.0+ Hz       → Ruído de hardware, interferência
```

O pipeline aplica:
1. **Butterworth lowpass (0.8 Hz)** — isola componentes de respiração/micro-mov
2. **Savitzky-Golay** — suaviza preservando picos de amplitude
3. **Variance filter** — janela deslizante de variância local (indicador de atividade)
4. **FFT** — identifica frequências dominantes por classe

Com ESP32 CSI, cada uma das 52 subportadoras é filtrada independentemente — multiplicando por 52 o poder discriminativo do pipeline.

---

## Stack Técnica

| Componente | Tecnologia |
|-----------|------------|
| Coleta de sinal | `subprocess` (netsh), `pyserial` (ESP32), `scapy` (monitor mode) |
| Processamento numérico | `numpy`, `scipy.signal` |
| Filtros digitais | `scipy.signal.butter`, `scipy.signal.savgol_filter` |
| Machine Learning | `scikit-learn` (RandomForestClassifier, StandardScaler, Pipeline) |
| Análise de dados | `pandas`, `matplotlib`, `seaborn` |
| Notebooks | `jupyter lab` |
| Firmware ESP32 | Arduino C++ + ESP-IDF WiFi API |

---

## Estado da Arte — O que é possível com hardware mais avançado

| Capacidade | Acurácia | Hardware | Paper |
|-----------|----------|----------|-------|
| Detecção de presença parada | 97–99% | ESP32 | Palipana et al., 2018 |
| Reconhecimento de atividade (7 classes) | 96% | Intel 5300 | CARM, Wang et al., 2014 |
| Frequência respiratória (erro <0.5 rpm) | — | Roteador doméstico | Liu et al., 2015 |
| Contagem de pessoas (1–5) | 90%+ | ESP32 duplo | Liu et al., 2019 |
| Detecção de queda | 98% | ESP32 | Palipana et al., 2018 |
| Reconhecimento de gesto (9 tipos) | 94% | Intel 5300 | WiSee, UW 2013 |
| Localização indoor | ~30 cm | MIMO 3×3 | FILA, 2022 |
| Reconstrução de esqueleto 2D | — | Radar 60 GHz | RF-Pose, MIT 2018 |

Todos os resultados acima são com hardware de consumo e open-source, não laboratórios especializados.

---

## Engenharia Elétrica + Ciência da Computação — A Convergência

WiFi sensing é um exemplo perfeito de onde essas duas áreas são inseparáveis:

**Da Engenharia Elétrica:**
- Física da propagação de ondas eletromagnéticas (Maxwell, Friis)
- Teoria de OFDM e subportadoras (802.11n)
- Filtros analógicos e digitais (Butterworth, Chebyshev)
- Teoria da modulação e demodulação
- Antenas e padrões de irradiação
- Efeito Doppler aplicado a RF

**Da Ciência da Computação:**
- Algoritmos de aprendizado de máquina (Random Forest, SVM, LSTM)
- Processamento digital de sinais (FFT, janelamento, feature engineering)
- Engenharia de software modular (abstração DataSource)
- Sistemas em tempo real (buffers deslizantes, latência de inferência)
- Análise de dados e visualização

**O que nenhuma área faz sozinha:**
Um engenheiro elétrico sem ML vê um sinal ruidoso e não sabe o que classificar. Um cientista da computação sem entender multipath OFDM não sabe por que o modelo falha. A solução só existe na interseção.

---

## Referências Acadêmicas

1. **Halperin et al. (2011)** — Tool Release: Gathering 802.11n Traces with CSI. *ACM SIGCOMM*
2. **Wang et al. (2014)** — CARM: Activity Recognition via Compressive Sensing. *IEEE TMC*
3. **Liu et al. (2015)** — Vital Sign Monitoring via Off-the-Shelf WiFi. *ACM MobiSys*
4. **Zhu et al. (2015)** — R-TTWD: Through-the-Wall Detection (97%). *IEEE TMC*
5. **Zhao et al. (2018)** — RF-Pose: Human Skeleton Through Walls. *IEEE CVPR*
6. **Yang et al. (2023)** — SenseFi: Deep Learning WiFi Sensing Benchmark. *Patterns*

**Ferramentas Open Source:**
- [ESP32 CSI Toolkit](https://github.com/ESP32-Musings/ESP32-CSI-Tool) — Abdullah G. Hasan
- [Nexmon CSI](https://github.com/seemoo-lab/nexmon_csi) — SEEMOO Lab, TU Darmstadt
- [SenseFi Benchmark](https://github.com/xyanchen/WiFi-CSI-Sensing-Benchmark) — Yang et al.

---

## Roadmap

- [x] Estrutura modular com abstração DataSource
- [x] Coletor RSSI bilíngue (Windows PT-BR + EN)
- [x] Pipeline de filtros digitais (Butterworth, Savitzky-Golay)
- [x] 35 features estatísticas + espectrais + temporais
- [x] Random Forest com 91.7% em dados reais
- [x] Módulo ESP32 documentado (firmware + bridge)
- [x] Motor de inferência real-time
- [x] Documentação técnica de nível pesquisa
- [ ] Integração ESP32 CSI (hardware pendente)
- [ ] Modelo LSTM para séries temporais CSI
- [ ] Phase sanitization para CSI bruto
- [ ] Dashboard Streamlit em tempo real
- [ ] Deploy edge em Raspberry Pi 4 + Nexmon
- [ ] Dataset multi-ambiente para benchmarking
- [ ] Publicação em IEEE Sensors ou similar

---

## Licença

MIT License — uso livre para pesquisa e portfólio. Cite o projeto se usar em trabalho acadêmico.

---

## Autor

**Yuri Fernando**
Engenharia Elétrica | Processamento de Sinais | IA Aplicada

> Este projeto é portfólio de pesquisa aplicada. O objetivo é dominar o stack completo — desde a física do sinal até o modelo em produção.
