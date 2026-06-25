# AuraSense — Referências Técnicas e Acadêmicas

## Papers Fundadores — WiFi Sensing

### [1] Halperin et al. (2011) — Intel 5300 CSI Tool
**"Tool Release: Gathering 802.11n Traces with Channel State Information"**  
*ACM SIGCOMM Computer Communication Review, 2011*

Primeiro paper a liberar uma ferramenta pública para captura de CSI em hardware comercial (Intel 5300). Demonstra que o CSI carrega muito mais informação que o RSSI sobre o estado do canal e do ambiente.

**Relevância:** É a origem de toda a área. A Intel 5300 ainda é usada em pesquisas hoje.

---

### [2] Wang et al. (2014) — CARM
**"CARM: Compressive Sensing based Activity Recognition in Multi-Modal Fusion"**  
*IEEE Transactions on Mobile Computing, 2014*

Classifica atividades humanas (caminhada, corrida, sentar, ficar de pé) usando CSI com **96% de acurácia**. Usa compressive sensing para reduzir dimensionalidade do CSI antes do ML.

**Relevância:** Benchmark de referência para classificação de atividades via WiFi.

---

### [3] Liu et al. (2015) — Vital Sign Monitoring
**"Tracking Vital Signs during Sleep Leveraging Off-the-Shelf WiFi"**  
*ACM MobiSys, 2015*

Detecta respiração (0.1–0.5 Hz) e frequência cardíaca através de paredes usando CSI de roteador doméstico padrão. Taxa de erro < 1 resp/min.

**Relevância:** Prova que sinais vitais são detectáveis via WiFi padrão — mas requer CSI, não RSSI.

---

### [4] Zhu et al. (2015) — R-TTWD
**"R-TTWD: Robust Device-Free Through-The-Wall Detection"**  
*IEEE Transactions on Mobile Computing, 2015*

Detecta presença **através de paredes** com 97% de acurácia usando apenas 802.11n padrão.

**Relevância:** "Ver através de paredes" é real — mas requer CSI e posicionamento controlado.

---

### [5] Zhao et al. (2018) — RF-Pose (MIT)
**"Through-Wall Human Pose Estimation Using Radio Signals"**  
*IEEE CVPR, 2018*

O paper mais impressionante da área: reconstrução de **esqueleto humano 2D** através de paredes usando sinais de rádio. Usa uma rede neural de estimativa de pose treinada com câmera como supervisão.

**Relevância:** Mostra o estado da arte absoluto da área. Ainda requer hardware especializado.  
**Link:** http://rfpose.csail.mit.edu/

---

### [6] Yang et al. (2023) — SenseFi
**"SenseFi: A Library and Benchmark for Deep Learning-Enhanced WiFi Human Sensing"**  
*Patterns (Cell Press), 2023*

Benchmark unificado com 6 datasets públicos de CSI, implementações PyTorch de 10+ modelos, métricas padronizadas. O "ImageNet do WiFi Sensing".

**Relevância:** Se quiser reproduzir resultados de pesquisa sem coletar dados, este é o ponto de partida.  
**GitHub:** https://github.com/xyanchen/WiFi-CSI-Sensing-Benchmark

---

## Ferramentas e Hardware

### ESP32 CSI Toolkit
**Abdullah G. Hasan (2021)**  
Firmware Arduino que habilita captura de CSI no ESP32 com taxa de até 100 samples/segundo.  
**GitHub:** https://github.com/ESP32-Musings/ESP32-CSI-Tool

---

### Nexmon CSI
**SEEMOO Lab, TU Darmstadt**  
Patch de firmware para placas WiFi Broadcom (Raspberry Pi 3/4) que habilita CSI.  
**GitHub:** https://github.com/seemoo-lab/nexmon_csi  
**Papel:** Permite usar um Raspberry Pi como receptor CSI alternativo ao ESP32.

---

### Intel 5300 CSI Tool
**Daniel Halperin, UW**  
Módulo de kernel Linux para captura de CSI em placas Intel 5300/5100.  
Requer hardware específico mas produz CSI de alta qualidade.

---

## Padronização Industrial

### Wi-Fi CERTIFIED Sensing™ (Wi-Fi Alliance, 2022)
A Wi-Fi Alliance criou uma certificação formal para dispositivos com capacidade de sensing. Qualcomm, Broadcom e outros já têm chips certificados.

**O que isso significa:** WiFi Sensing está saindo da academia e entrando em produtos de consumo (smart home, saúde domiciliar, alarmes).

---

## Conceitos Técnicos — Referências de Estudo

| Conceito | Onde estudar |
|---------|-------------|
| Propagação multipath | Rappaport, "Wireless Communications" (Prentice Hall) |
| OFDM e subportadoras | Proakis & Salehi, "Digital Communications" |
| Filtros digitais (Butterworth, Savitzky-Golay) | Oppenheim & Schafer, "Digital Signal Processing" |
| Feature engineering para séries temporais | Keogh & Kasetty, "On the Need for Time Series Data Mining Benchmarks" |
| Efeito Doppler em radar | Skolnik, "Introduction to Radar Systems" |
| CNN 1D para séries temporais | Fawaz et al., "Deep Learning for Time Series Classification: A Review" (2019) |

---

## Datasets Públicos para Praticar sem Hardware

| Dataset | Descrição | Acesso |
|---------|-----------|--------|
| **UT-HAR** | CSI 802.11n, 7 atividades, 10 sujeitos | SenseFi benchmark |
| **Widar3.0** | Gestos de mão via CSI, cross-domain | IEEE DataPort |
| **ARIL** | CSI em múltiplos ambientes e posições | GitHub ARIL |
| **SignFi** | 276 sinais de linguagem de sinais via CSI | IEEE DataPort |

---

## Por onde continuar

1. **Nível iniciante:** Rodar os notebooks com dados simulados, entender o pipeline
2. **Nível intermediário:** Ativar módulo ESP32, coletar dados reais de CSI
3. **Nível avançado:** Reproduzir resultados do SenseFi benchmark com PyTorch
4. **Nível pesquisa:** Propor variação metodológica (novo ambiente, novo modelo, fusão com outro sensor)
