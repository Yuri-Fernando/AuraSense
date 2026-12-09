# 📡 AuraSense — detecção de presença e atividade humana via sinais WiFi passivos (RSSI → CSI)

### Python · NumPy/SciPy (DSP) · scikit-learn · Jupyter · ESP32 (CSI) · IoT

> **Seu corpo distorce o campo eletromagnético ao redor. O AuraSense transforma essa perturbação em dados.**

![Python](https://img.shields.io/badge/Python-3.10-blue?logo=python)
![Jupyter](https://img.shields.io/badge/Jupyter-Notebook-orange?logo=jupyter)
![scikit-learn](https://img.shields.io/badge/scikit--learn-ML-red?logo=scikit-learn)
![ESP32](https://img.shields.io/badge/ESP32-CSI-323232?logo=espressif)
![Status](https://img.shields.io/badge/Status-Em%20Desenvolvimento-yellow)
![License](https://img.shields.io/badge/licen%C3%A7a-n%C3%A3o%20definida-4a5563)

---

## Status

🟡 **Em desenvolvimento — Pipeline RSSI funcional + evolução para CSI**

A versão atual do AuraSense possui um pipeline funcional de aquisição de RSSI, processamento digital de sinais, extração de features, classificação com Machine Learning e inferência em tempo real.

A validação inicial foi realizada com **dados reais coletados em ambiente doméstico**, atingindo **91,7% de acurácia na detecção de movimento utilizando RSSI**.

A próxima etapa envolve a integração da aquisição de **CSI utilizando ESP32**, além de evolução do modelo, expansão do dataset e desenvolvimento de novas interfaces de monitoramento.

---

## Descrição / Contexto

**AuraSense** é um sistema de pesquisa aplicada para explorar **WiFi Sensing**, utilizando sinais de rádio presentes no ambiente como fonte de informação para detectar presença e atividade humana sem depender de câmeras, microfones ou sensores físicos dedicados.

O projeto investiga como alterações na propagação do sinal WiFi provocadas pela presença e movimentação de pessoas podem ser capturadas, processadas e classificadas utilizando **Processamento Digital de Sinais (DSP)** e **Machine Learning**.

O pipeline foi estruturado de ponta a ponta:

```text
WiFi Signal
    ↓
RSSI / CSI
    ↓
Signal Collection
    ↓
Digital Filtering
    ↓
Sliding Windows
    ↓
Feature Engineering
    ↓
Machine Learning
    ↓
Real-Time Inference
```

---

## 🎯 Objetivo

O objetivo do AuraSense é desenvolver uma arquitetura modular para experimentação com **sensing por WiFi**, permitindo substituir a fonte de aquisição sem reescrever as demais etapas do pipeline.

A implementação atual utiliza RSSI coletado por interfaces WiFi convencionais e possui uma camada de aquisição preparada para receber **CSI de ESP32** em uma etapa posterior.

---

## ⚙️ Funcionalidades

### Coleta

* Coleta de RSSI utilizando `netsh` no Windows;
* Parser compatível com saída PT-BR e EN;
* Abstração `DataSource` para desacoplamento da origem dos dados;
* Coletor preparado para futura aquisição de CSI via ESP32;
* Suporte planejado para outras fontes de aquisição.

### Processamento de sinais

* Remoção de outliers;
* Normalização;
* Filtro Butterworth;
* Filtro Savitzky-Golay;
* Análise de variância local;
* Janelamento temporal;
* Análise espectral utilizando FFT.

### Feature Engineering

O pipeline atual possui **35 features**, organizadas em três grupos:

* **Estatísticas:** média, desvio padrão, skewness, kurtosis e outras medidas;
* **Espectrais:** características derivadas da FFT e bandas de frequência;
* **Temporais:** Hjorth parameters, autocorrelação e estatísticas de diferenças.

### Machine Learning

* Threshold-based baseline;
* Random Forest;
* Gradient Boosting;
* StandardScaler;
* Pipeline do scikit-learn;
* Avaliação por métricas de classificação;
* Feature importance.

### Inferência

* Buffer deslizante;
* Processamento contínuo;
* Classificação em tempo real;
* Callback de previsão;
* Indicadores visuais do resultado.

---

## 📊 Resultados Atuais

Os primeiros experimentos utilizaram **dados reais coletados em ambiente doméstico**, com amostras de RSSI obtidas a partir de uma rede WiFi de 2,4 GHz.

```text
Samples:              154
Classes:              76 empty / 78 person
Sampling rate:        2 Hz
RSSI empty:           -44 dBm
RSSI person:          -36 a -52 dBm
Random Forest:        91.7% accuracy
Synthetic backtest:   95% accuracy
```

As features que apresentaram maior poder discriminativo nesse experimento foram:

```text
mean_abs_diff
diff_std
zero_crossings
```

Essas variáveis capturam principalmente alterações temporais associadas ao movimento.

> **Importante:** o resultado de 91,7% refere-se ao experimento realizado com o conjunto de dados coletado para este projeto. Não representa desempenho universal do método em diferentes ambientes.

---

## Limitação da Versão RSSI

A versão atual utiliza RSSI, que fornece uma representação relativamente limitada do canal WiFi.

Por isso, o escopo atual concentra-se principalmente em **detecção de movimento e variações de atividade**, enquanto capacidades mais sofisticadas, como presença parada, sinais vitais ou estimativa de pose, dependem de informações mais ricas obtidas através de CSI.

Essa separação também aparece na arquitetura do RuView, que utiliza RSSI como caminho de sensing mais simples e CSI para tarefas mais avançadas de percepção do ambiente.

---

## 🏗️ Arquitetura

O AuraSense está dividido em cinco camadas:

```text
┌─────────────────────────────────────────────────────────┐
│                      AuraSense                          │
├─────────────────┬───────────────────────────────────────┤
│ CAMADA 1        │ Coleta de Sinal                       │
│ collection/     │ RSSI / CSI / DataSource              │
├─────────────────┼───────────────────────────────────────┤
│ CAMADA 2        │ Pré-processamento                     │
│ preprocessing/  │ limpeza / filtros / windowing       │
├─────────────────┼───────────────────────────────────────┤
│ CAMADA 3        │ Feature Engineering                   │
│ features/       │ estatísticas / espectrais / temporais│
├─────────────────┼───────────────────────────────────────┤
│ CAMADA 4        │ Machine Learning                      │
│ models/         │ baseline / RF / GBM                  │
├─────────────────┼───────────────────────────────────────┤
│ CAMADA 5        │ Inferência                            │
│ inference/      │ realtime engine / callbacks          │
└─────────────────┴───────────────────────────────────────┘
```

A arquitetura foi desenhada para permitir a substituição da fonte de sensing mantendo as etapas downstream do pipeline.

---

## Fonte de Dados

### RSSI — disponível atualmente

```text
PC / Laptop WiFi
       ↓
Windows netsh
       ↓
RSSI
       ↓
AuraSense Pipeline
```

### CSI — em desenvolvimento

```text
ESP32 #1
   ↓
WiFi transmission
   ↓
ESP32 #2
   ↓
CSI extraction
   ↓
Serial / CSV
   ↓
AuraSense Pipeline
```

O módulo ESP32 já possui firmware TX/RX e uma bridge serial documentados, permitindo evoluir a aquisição sem alterar as demais camadas do pipeline.

---

## Módulo ESP32 — Evolução para CSI

A arquitetura possui um módulo experimental para substituir a aquisição RSSI por **Channel State Information (CSI)**.

### Hardware

* 2 × ESP32 DevKit V1;
* 2 × cabos USB;
* Um ESP32 configurado como transmissor;
* Um ESP32 configurado como receptor.

### Firmware

```text
esp32_module/
└── firmware/
    ├── tx/
    │   └── csi_transmitter.ino
    └── rx/
        └── csi_receiver.ino
```

### Bridge

```bash
python esp32_module/bridge/serial_bridge.py --port COM3 --duration 60
```

A ideia é permitir a troca da fonte de aquisição sem modificar as etapas de filtragem, feature engineering, modelagem e inferência:

```python
# RSSI
from src.collection.rssi_scanner_v2 import WifiMetricsCollectorV2
collector = WifiMetricsCollectorV2()

# CSI
from src.collection.esp32_collector import ESP32CSICollector
collector = ESP32CSICollector(port="COM3")
```

A interface `DataSource` foi criada justamente para esse desacoplamento.

---

## Processamento de Sinais

O pipeline atual utiliza filtros digitais para reduzir ruído e destacar componentes relevantes do sinal.

### Etapas

```text
Raw Signal
    ↓
Outlier Removal
    ↓
Butterworth Low-Pass
    ↓
Savitzky-Golay
    ↓
Variance Analysis
    ↓
Sliding Window
    ↓
FFT / Feature Extraction
```

### Componentes utilizadas

* **Butterworth:** filtragem passa-baixa;
* **Savitzky-Golay:** suavização preservando características locais;
* **Variance Filter:** identificação de alterações de atividade;
* **FFT:** análise das componentes espectrais;
* **Sliding Windows:** transformação do fluxo contínuo em amostras classificáveis.

---

## 📁 Estrutura do repositório

```text
AuraSense/
│
├── notebooks/
│   ├── 01_coleta_v2.ipynb
│   ├── 01_coleta_rssi.ipynb
│   ├── 02_processamento_sinal.ipynb
│   ├── 03_features_e_modelos.ipynb
│   └── 04_inferencia_realtime.ipynb
│
├── src/
│   ├── collection/
│   │   ├── base_collector.py
│   │   ├── rssi_scanner.py
│   │   ├── rssi_scanner_v2.py
│   │   └── esp32_collector.py
│   │
│   ├── preprocessing/
│   │   ├── cleaner.py
│   │   ├── filters.py
│   │   └── windowing.py
│   │
│   ├── features/
│   │   ├── statistical.py
│   │   ├── spectral.py
│   │   ├── temporal.py
│   │   └── pipeline.py
│   │
│   ├── models/
│   │   ├── baseline.py
│   │   └── classical.py
│   │
│   └── inference/
│       └── realtime_engine.py
│
├── esp32_module/
│   ├── firmware/
│   │   ├── tx/
│   │   └── rx/
│   └── bridge/
│       └── serial_bridge.py
│
├── data/
│   ├── raw/
│   └── processed/
│
├── docs/
│   ├── teoria_csi_rssi.md
│   ├── calibracao.md
│   ├── referencias.md
│   ├── por_que_rssi_puro_nao_funciona.md
│   └── wifi_sensing_deep_dive.md
│
├── requirements.txt
├── environment.yml
└── README.md
```

A estrutura atual separa aquisição, processamento, features, modelos e inferência, além de manter o módulo ESP32 isolado da aplicação principal.

---

## ▶️ Como rodar localmente

### Requisitos

* Python 3.10+
* Windows 10/11 para coleta RSSI real;
* Adaptador WiFi conectado;
* Jupyter Notebook ou JupyterLab.

### Instalação

```bash
git clone https://github.com/Yuri-Fernando/AuraSense.git
cd AuraSense

pip install -r requirements.txt
```

Ou utilizando Conda:

```bash
conda env create -f environment.yml
conda activate aurasense
```

Inicialize o Jupyter:

```bash
jupyter lab
```

---

## Notebook Principal

O fluxo recomendado para avaliação da versão RSSI é:

```text
notebooks/01_coleta_v2.ipynb
```

### Etapas do notebook

| Etapa             | Função                                |
| ----------------- | ------------------------------------- |
| Setup             | Inicialização e configuração          |
| Diagnóstico       | Detecção do sistema e parsing do WiFi |
| Backtest          | Validação com dados sintéticos        |
| ML Backtest       | Avaliação do pipeline                 |
| Coleta Real       | Aquisição de dados                    |
| Visualização      | Comparação entre classes              |
| Análise Espectral | FFT e análise de variância            |
| ML Real           | Treinamento e avaliação               |
| Diagnóstico       | Resumo dos resultados                 |

---

## 🛠️ Tecnologias

| Categoria        | Tecnologias                                      |
| ---------------- | ------------------------------------------------ |
| Linguagem        | Python 3.10                                      |
| Data Science     | NumPy · Pandas                                   |
| DSP              | SciPy · FFT · Butterworth · Savitzky-Golay       |
| Machine Learning | scikit-learn · Random Forest · Gradient Boosting |
| Visualização     | Matplotlib · Seaborn                             |
| Notebooks        | Jupyter                                          |
| Aquisição        | Windows `netsh` · pyserial                       |
| Hardware         | ESP32                                            |
| Firmware         | Arduino C++ · ESP-IDF WiFi API                   |

---

## O que este projeto demonstra

* Processamento Digital de Sinais aplicado a dados reais;
* WiFi Sensing;
* Aquisição e processamento de RSSI;
* Preparação para aquisição de CSI;
* Engenharia de features estatísticas, temporais e espectrais;
* Análise no domínio do tempo e frequência;
* Machine Learning aplicado a sinais;
* Construção de pipelines modulares;
* Inferência em tempo real;
* Integração Python + sistemas embarcados;
* ESP32 e aquisição de sinais;
* Abstração de fontes de dados;
* Integração entre Engenharia Elétrica e Ciência da Computação.

---

## Engenharia Elétrica + Ciência da Computação

O AuraSense está diretamente na interseção entre duas áreas.

### Engenharia Elétrica

* Propagação de ondas eletromagnéticas;
* Multipath;
* OFDM;
* Subportadoras WiFi;
* Filtros digitais;
* Antenas;
* Processamento de sinais;
* Efeito Doppler.

### Ciência da Computação

* Machine Learning;
* Feature Engineering;
* Classificação;
* Processamento de dados;
* Arquitetura modular;
* Sistemas em tempo real;
* Inferência contínua;
* Visualização e experimentação.

O objetivo do projeto é justamente explorar essa interseção de forma experimental e reproduzível.

---

## 🚀 Aplicações Potenciais

O WiFi Sensing possui aplicações potenciais em diferentes contextos, mas cada aplicação exige validação específica, hardware e datasets apropriados.

Entre as possibilidades investigadas no projeto estão:

* Smart Home;
* Monitoramento de ocupação;
* Detecção de movimento;
* Automação baseada em presença;
* Segurança não baseada em câmeras;
* Monitoramento ambiental;
* Sistemas assistivos;
* Pesquisa em sinais fisiológicos;
* Cidades inteligentes;
* Reconhecimento de atividades.

> As aplicações acima representam **direções de pesquisa e possíveis extensões**, não resultados já validados pelo AuraSense.

---

## Relação com Trabalhos de Referência

O projeto utiliza como referência o ecossistema de pesquisa em **WiFi Sensing e CSI**, incluindo ferramentas e trabalhos acadêmicos relacionados à extração de CSI, reconhecimento de atividade, sinais vitais e percepção do ambiente.

O **RuView**, por exemplo, utiliza uma arquitetura de sensing baseada em CSI e mantém também um caminho RSSI para detecção mais simples de presença e movimento. Sua documentação atual diferencia explicitamente as capacidades de RSSI e CSI e utiliza uma arquitetura modular para coleta, processamento e visualização.

O AuraSense segue uma filosofia semelhante de **separação entre aquisição, processamento, modelagem e inferência**, mas mantém uma implementação própria voltada à experimentação com Python, DSP, Machine Learning e ESP32.

---

## Estado da Arte

O repositório mantém referências a trabalhos acadêmicos e ferramentas relacionadas a WiFi Sensing, incluindo:

* Halperin et al. — CSI em redes 802.11n;
* Wang et al. — reconhecimento de atividades;
* Liu et al. — monitoramento de sinais vitais;
* RF-Pose;
* SenseFi;
* ESP32 CSI Toolkit;
* Nexmon CSI.

Os resultados apresentados nessa literatura devem ser interpretados como **referências externas**, não como desempenho do AuraSense.

---

## 🗺️ Roadmap

### Concluído

* [x] Estrutura modular com abstração `DataSource`
* [x] Coletor RSSI bilíngue PT-BR / EN
* [x] Pipeline de filtros digitais
* [x] 35 features estatísticas, espectrais e temporais
* [x] Random Forest com 91,7% no experimento real
* [x] Módulo ESP32 documentado
* [x] Firmware TX/RX
* [x] Serial bridge
* [x] Motor de inferência em tempo real
* [x] Documentação técnica

### Em desenvolvimento / planejado

* [ ] Integração completa da aquisição ESP32 CSI
* [ ] Dataset com múltiplos ambientes
* [ ] Avaliação mais robusta de generalização
* [ ] Modelos para séries temporais, incluindo LSTM
* [ ] Phase sanitization para CSI
* [ ] Dashboard Streamlit em tempo real
* [ ] Execução em edge device
* [ ] Benchmark entre RSSI e CSI
* [ ] Avaliação em diferentes configurações de ambiente

A integração CSI, LSTM, dashboard, edge deployment e dataset multiambiente já fazem parte do roadmap do projeto original.

---

## ⚠️ Limitações Atuais

* RSSI possui resolução limitada para sensing avançado;
* A coleta atual depende do ambiente e do adaptador WiFi;
* O dataset experimental ainda é pequeno;
* Resultados podem variar conforme posicionamento, obstáculos, pessoas e configuração da rede;
* A validação atual está concentrada principalmente em detecção de movimento;
* CSI ainda está em fase de integração;
* Não há validação clínica ou aplicação médica no escopo atual.

---

> **AuraSense é um projeto de pesquisa aplicada em evolução.**
>
> O objetivo é explorar o pipeline completo — da aquisição do sinal e processamento físico até a classificação por Machine Learning e inferência em tempo real.

---

## Status

🟡 **Em desenvolvimento — pipeline RSSI funcional + evolução para CSI.** Validação inicial com dados reais em ambiente doméstico (91,7% de acurácia na detecção de movimento com RSSI); integração de CSI via ESP32 em andamento.

---

## 🤖 Autor

**Yuri Fernando Dubbern**

Engenharia Elétrica · Ciência da Computação · Inteligência Artificial ·
Sistemas Embarcados · Projeto de Hardware · Pesquisa e Desenvolvimento

[LinkedIn](https://www.linkedin.com/in/yuridubbern) · [GitHub](https://github.com/Yuri-Fernando) · [Lattes](http://lattes.cnpq.br/7151392692642166) · [Linktree](https://linktr.ee/yuri.f.dubbern)

---

## Licença

Sem licença definida no repositório; todos os direitos reservados ao autor. (A versão anterior deste README citava "MIT License — uso livre para pesquisa e portfólio", mas não há arquivo `LICENSE` no repositório.)

Para utilização em trabalhos acadêmicos, cite este repositório e as referências utilizadas pelo projeto.
