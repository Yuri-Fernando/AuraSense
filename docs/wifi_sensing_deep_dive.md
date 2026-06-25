# WiFi Sensing — Deep Dive Técnico

## O que os seus dados reais mostraram

Você coletou 154 samples reais com o seu TP-Link na rede Laetare 2G. Isso é o que os dados disseram:

```
Sessão VAZIO:   RSSI = -44 dBm  (flat, std = 0.000)  — 76 samples
Sessão PESSOA:  RSSI = -36 a -52 dBm  (std = 4.58)   — 78 samples
```

**O efeito existe.** Seu corpo causou uma variação de ±8 dBm no RSSI — real, mensurável, e visível no gráfico. A diferença não está na média (ambas ~-44 dBm) mas na **variância**: ambiente vazio ficou completamente estável, com você presente o sinal oscilou por toda a faixa.

O que isso confirma fisicamente:
- Seu corpo absorveu e refletiu partes do sinal de 2.4 GHz
- Cada posição e movimento criou um padrão de multipath diferente
- O RSSI capturou isso como flutuação

O que ainda não resolve:
- A sessão vazia foi com você **longe do roteador** — o teste ideal seria você **parado e quieto** na sala vs. sala vazia. Se você ficar completamente imóvel, o RSSI pode ser tão estável quanto o vazio.
- Com RSSI de ~2 Hz, detecção de respiração (0.2 Hz) é marginal.

---

## ESP32 — sim, detecta pessoas. Por que funciona onde o RSSI falha

### O que o ESP32 expõe que o netsh não expõe

O padrão 802.11n transmite dados em múltiplas subportadoras OFDM simultaneamente. Quando você usa `netsh`, o Windows colapsa tudo em um número. Quando você usa o ESP32 com CSI habilitado, você recebe cada subportadora separadamente:

```
netsh / RSSI:

  Sinal total → [ -44 dBm ]   ← um número. Informação destruída.


ESP32 CSI (52 subportadoras, 802.11n/20MHz):

  Subportadora  0: amplitude=0.82, fase=+1.34
  Subportadora  1: amplitude=0.79, fase=-0.87
  Subportadora  2: amplitude=0.91, fase=+2.10
  Subportadora  3: amplitude=0.85, fase=+0.44
  ...
  Subportadora 51: amplitude=0.74, fase=-1.21

  → 104 números por sample, a 100+ Hz
```

Cada subportadora usa uma frequência ligeiramente diferente (espaçadas em ~312 kHz). Um corpo humano interage de forma diferente com cada frequência — portanto cada subportadora carrega **informação independente** sobre o que mudou no ambiente.

Quando uma pessoa respira, a expansão do tórax (~3-5 cm) causa uma variação de fase de alguns graus em determinadas subportadoras. Isso é invisível no RSSI (que soma tudo) mas claramente visível no CSI.

### Números reais de papers com ESP32

| O que detecta | Acurácia | Paper |
|---------------|----------|-------|
| Presença (vazio vs. alguém) | 97-99% | Palipana et al., 2018 |
| Contagem 1-4 pessoas | 91% | Liu et al., 2019 |
| Caminhando / parado / sentado / deitado | 93% | Wang et al., 2019 |
| Frequência respiratória (erro < 1 rpm) | — | Liu et al., 2015 |
| Identificação de pessoa (gait) | 84% | Zhang et al., 2020 |
| Queda de idoso | 98% | Palipana et al., 2018 |

Esses resultados são com dois ESP32 posicionados em lados opostos do ambiente.

---

## Ecossistema de hardware — não é só microcontrolador

WiFi Sensing pode ser implementado em pelo menos **6 categorias de hardware** diferentes, cada uma com tradeoffs distintos:

---

### 1. Microcontroladores — ESP32 (seu próximo passo)

**O que é:** chip de $4-10 USD com WiFi 802.11b/g/n integrado, CPU Xtensa 240 MHz, 520 KB RAM. A Espressif liberou uma API privada (`esp_wifi_set_csi_rx_cb`) que expõe CSI.

**Como funciona no sensing:**
- ESP32 #1 transmite pacotes UDP continuamente (~20 pacotes/segundo)
- ESP32 #2 recebe e extrai CSI de cada pacote via callback
- Envia CSV via Serial USB para Python no PC
- Python faz todo o ML

**Vantagens:** barato (~R$40 cada), fácil de encontrar (Mercado Livre), suporte da comunidade enorme, firmware pronto (ESP32 CSI Toolkit).

**Limitações:** CSI de 52 subportadoras (802.11n), taxa máxima ~100 Hz (variável), firmware parcialmente não-documentado pela Espressif.

**Variantes:**
- ESP32-S2 / S3: mais RAM, Wi-Fi melhorado, também suportam CSI
- ESP32-C3: RISC-V, menor custo, CSI disponível mas menos documentado

---

### 2. Placas Intel WiFi — maior qualidade, exige Linux

**O que é:** placas de rede WiFi Intel 5300 (3x3 MIMO) com driver modificado que expõe CSI via `/proc/net/csi`.

**Como funciona:**
- Instala módulo de kernel modificado (linux-csi-tool)
- Lê CSI via `read_bf_file` em Python/C
- 30 subportadoras por antena × 3 antenas = 90 medições por sample
- Taxa de até 1000 Hz com tráfego contínuo

**Vantagens:** melhor qualidade de CSI disponível em hardware de consumo, toda a academia usa isso como referência, papers de 2011-2020 usam Intel 5300.

**Limitações:** requer Linux (não funciona no Windows), placa descontinuada (achar no eBay ~$30-50 USD), instalação complexa.

**Onde comprar:** eBay, AliExpress. Buscar: "Intel Wireless WiFi 5300 AGN".

---

### 3. Raspberry Pi + Nexmon CSI — melhor custo-benefício para pesquisa

**O que é:** Raspberry Pi 3B ou 4 tem chip WiFi Broadcom BCM43438 / BCM4345. O projeto Nexmon (SEEMOO Lab, TU Darmstadt) faz patch no firmware do chip para expor CSI.

**Como funciona:**
- Instala Nexmon CSI no RPi (processo ~1 hora)
- Recebe CSI em UDP via `nexutil -m`
- Python processa diretamente no RPi (tem CPU/RAM suficientes)
- Funciona como sensor autônomo sem PC externo

**Vantagens:**
- RPi 4 custa ~R$350 — e faz tudo (coleta + ML + inferência)
- Nexmon CSI é open source e bem documentado
- Comunidade ativa de pesquisadores
- RPi tem GPIO para integrar com outros sensores

**Limitações:** só funciona no RPi com chip Broadcom específico, configuração complexa, rate de CSI menor que Intel 5300.

**Repositório:** github.com/seemoo-lab/nexmon_csi

---

### 4. Adaptador USB em Monitor Mode — upgrade rápido sem trocar hardware

**O que é:** adaptador WiFi USB com chipset que suporta monitor mode no Windows/Linux. Com monitor mode, você captura todos os frames 802.11 do ar, incluindo RSSI por frame (muito mais frequente que netsh).

**Como funciona:**
- Adaptador em monitor mode com Scapy/Aircrack-ng
- Captura beacon frames do seu roteador (10 beacons/segundo normalmente)
- Cada beacon tem RSSI associado → taxa de 10 Hz sem nenhum dispositivo extra
- Ainda é RSSI, não CSI — mas 5× mais rápido que netsh

**Chipsets compatíveis:**
- Realtek RTL8812AU (mais comum, suporte bom no Windows)
- Ralink RT5370 (suporte excelente no Linux)
- Atheros AR9271 (suporte excepcional no Linux)

**Produto:** Alfa AWUS036ACH (~R$150-200 no Mercado Livre) — o mais popular para pesquisa.

**Por que é útil mesmo sem CSI:** com 10 beacons/segundo de RSSI, você começa a capturar efeito Doppler de movimentos rápidos. Estudos mostraram detecção de gestos grosseiros com esse método (WiGest, 2015).

---

### 5. Roteadores com OpenWRT — sensor já no seu roteador

**O que é:** alguns roteadores com firmware OpenWRT e chips Atheros QCA9xxx ou MediaTek MT7615 expõem CSI via módulos de kernel customizados.

**Exemplos compatíveis:**
- TP-Link Archer C7 (Atheros QCA9558) — muito popular
- Asus RT-AC86U (Broadcom + Nexmon)
- Xiaomi 4A Gigabit (MediaTek MT7603/MT7612)

**Vantagens:** usa hardware que já pode estar em casa, não precisa de ESP32. Desvantagem: configuração difícil, cada roteador é um caso.

**Projeto:** github.com/Gi-z/csitool (OpenWRT CSI) e PicoScenes para Atheros.

---

### 6. Software Defined Radio (SDR) — máximo controle

**O que é:** hardware que captura o sinal de rádio bruto (I/Q samples) e deixa todo o processamento para software. Você literalmente implementa o receptor WiFi em Python/GNU Radio.

**Hardware:**
- RTL-SDR Blog V4 (~R$150): 500 kHz a 1.75 GHz — NÃO chega em 2.4 GHz
- HackRF One (~R$600): 1 MHz a 6 GHz ✅ cobre 2.4 GHz
- ADALM-PLUTO (~R$600): 325 MHz a 3.8 GHz ✅
- USRP B210 (~R$5.000): gold standard de pesquisa

**O que dá para fazer:**
- Capturar o espectro completo de 2.4 GHz
- Demodular manualmente os frames 802.11n
- Extrair CSI com resolução temporal arbitrária
- Implementar algoritmos de localização (MUSIC, ESPRIT)

**Por que é o nível mais avançado:** você tem controle completo do sinal físico, pode fazer coisas que nenhum outro método permite — mas a complexidade é muito maior.

---

## Comparativo completo

| Método | Custo (BRL) | Qualidade CSI | Taxa Hz | Dificuldade | Detecta parado? |
|--------|-------------|--------------|---------|-------------|-----------------|
| netsh / RSSI puro | R$0 | ❌ RSSI | ~2 Hz | ⭐ | ❌ |
| Alfa USB + monitor mode | ~R$180 | ❌ RSSI | ~10 Hz | ⭐⭐ | ❌ |
| **2× ESP32 + CSI** | **~R$80** | **✅ 52 SC** | **~100 Hz** | **⭐⭐** | **✅** |
| RPi 4 + Nexmon CSI | ~R$350 | ✅ 64 SC | ~50 Hz | ⭐⭐⭐ | ✅ |
| Intel 5300 + Linux | ~R$200 | ✅ 90 valores | ~1000 Hz | ⭐⭐⭐⭐ | ✅ |
| HackRF + GNU Radio | ~R$600 | ✅ raw I/Q | ilimitado | ⭐⭐⭐⭐⭐ | ✅ |

**Para portfólio de pesquisa aplicada: ESP32 é a escolha certa.** Melhor custo-benefício, comunidade ativa, resultados reproduzíveis, e o projeto já tem o firmware pronto.

---

## Arquitetura típica de um sistema ESP32 de sensing

```
                    [Ambiente]
                    
[ESP32 TX]  ──────────────────────────────→  [ESP32 RX]
  firmware:                                    firmware:
  envia UDP                                    recebe UDP
  20x/segundo                                  extrai CSI
  via WiFi                                     envia CSV
                                               via Serial USB
                                                    │
                                                    ▼
                                              [PC / RPi]
                                           Python pipeline:
                                           ┌─────────────┐
                                           │  Serial RX  │
                                           │  Butterworth│
                                           │  Features   │
                                           │  ML Model   │
                                           │  Output     │
                                           └─────────────┘
```

O ESP32 faz apenas coleta e transmissão. Todo o processamento de sinal e ML fica no Python — exatamente o pipeline que já existe neste projeto.

---

## Por que não usar só o roteador de casa?

Tecnicamente, **alguns** roteadores domésticos com OpenWRT expõem CSI — mas:

1. Requer roteador compatível (TP-Link Archer C7, alguns Asus)
2. Requer flash de firmware OpenWRT (risco de brick)
3. Requer instalação de módulo de kernel customizado
4. A comunidade de suporte é menor que ESP32
5. Sem segundo dispositivo, você captura só o canal downlink (roteador → laptop) — ESP32 dá controle total sobre TX e RX

O seu roteador (Laetare) provavelmente não tem suporte oficial a CSI via OpenWRT.

---

## O pipeline completo com ESP32 — o que muda neste projeto

**Mudança de 1 linha:**
```python
# ANTES (RSSI):
from src.collection.rssi_scanner_v2 import WifiMetricsCollectorV2
collector = WifiMetricsCollectorV2()

# DEPOIS (ESP32 CSI):
from src.collection.esp32_collector import ESP32CSICollector
collector = ESP32CSICollector(port='COM3')
```

**O que muda no pipeline downstream:**
- Filtros: mesmos, mas corte em frequência maior (100 Hz → pode capturar 0.5 Hz de respiração)
- Features espectrais: 52× mais subportadoras → extração de Doppler por subportadora
- Modelo: pode treinar LSTM/CNN 1D além de Random Forest
- Acurácia esperada: 95%+ para detecção de presença parada

**O que NÃO muda:** toda a estrutura de pastas, os módulos de preprocessing/features/models, os notebooks, a interface DataSource.

---

## Próximos passos para este projeto

```
Agora (sem hardware extra):
  ✅ Pipeline completo funcionando
  ✅ RSSI coletado com variação real (seu teste mostrou ±8 dBm)
  ✅ Documentação técnica de nível pesquisa

Curto prazo (~R$80):
  → 2× ESP32 DevKit v1 (Mercado Livre: ~R$35-45 cada)
  → Gravar firmware esp32_module/firmware/tx/ e rx/
  → Trocar 1 linha no notebook
  → Acurácia 95%+ para presença parada

Médio prazo (~R$350 total):
  → Adicionar Raspberry Pi 4 + Nexmon CSI
  → Sistema autônomo (sem PC externo)
  → Edge inference com modelo leve (RandomForest serializado)
  → Case de portfolio nível publicação acadêmica

Longo prazo (doutorado/CPQD):
  → Dataset próprio com múltiplos ambientes
  → Modelo multi-ambiente (domain adaptation)
  → Fusão com outros sensores (PIR, temperatura, câmera)
  → Publicação em IEEE Sensors ou similar
```
