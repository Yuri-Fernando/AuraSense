# AuraSense — Teoria: CSI vs RSSI

## O problema de medir ondas de rádio

O WiFi opera em frequências de 2.4 GHz e 5 GHz. Quando uma onda eletromagnética viaja pelo ar, ela:
- Vai diretamente do transmissor ao receptor (Line of Sight — LOS)
- Reflete em paredes, móveis e superfícies (NLoS)
- É parcialmente absorvida por corpos humanos (água absorve ondas de 2.4 GHz)
- Se difrata em bordas e cantos

Quando um corpo humano entra no ambiente, ele **altera os caminhos** que o sinal percorre. Isso se chama **multipath propagation variation**.

---

## RSSI — Received Signal Strength Indicator

O RSSI colapsa toda a energia do sinal em **um único número** em dBm.

```
RSSI = somatório de energia de TODOS os caminhos = um único valor
```

**Problema:** ao somar tudo, perdemos a informação sobre quais caminhos mudaram.
É como tentar entender uma música ouvindo apenas o volume total, sem timbre, frequência ou ritmo.

**O que dá para fazer com RSSI:**
- Ver variação quando há movimento grande próximo ao roteador
- Detectar eventos óbvios (porta batendo, pessoa andando muito perto)
- Aprender o pipeline de ML sem hardware especial

**O que não dá:**
- Distinguir pessoa parada de ambiente vazio com confiança
- Detectar respiração
- Classificar atividades

---

## CSI — Channel State Information

O CSI vem do padrão 802.11n/ac. Em vez de um valor, fornece:

```
Para cada subportadora OFDM:
  H(f) = amplitude + fase

802.11n com 20 MHz: 52 subportadoras
802.11n com 40 MHz: 114 subportadoras
```

Cada subportadora usa uma frequência ligeiramente diferente. Como cada frequência
interage diferentemente com o ambiente, cada subportadora carrega informação
**independente** sobre o que mudou no espaço.

```
Sinal CSI = vetor de 52 números complexos
         = muito mais informação sobre o estado do canal
         = capaz de detectar variações minúsculas
```

**Analogia:** RSSI é uma foto em preto e branco de baixa resolução. CSI é uma foto colorida em alta resolução. Os dois mostram o ambiente — mas o segundo mostra muito mais detalhes.

---

## Por que o corpo humano é detectável

O corpo humano é composto de ~60% de água. Água é um absorvedor de micro-ondas
(é por isso que o micro-ondas funciona). A frequência 2.4 GHz é especialmente
eficiente nisso.

Quando uma pessoa entra no caminho entre TX e RX:
1. Absorve parte da energia (sinal fica mais fraco em certas subportadoras)
2. Cria novos caminhos de reflexão (sinal chega de novos ângulos)
3. Introduz efeito Doppler quando se move (variação de fase proporcional à velocidade)

Esses três efeitos são mensuráveis no CSI. Com ML, o modelo aprende a reconhecer
os padrões causados por presença, movimento, e até padrões respiratórios.

---

## Faixas de frequência de movimento humano

| Atividade | Frequência de variação no CSI |
|-----------|------------------------------|
| Respiração em repouso | 0.1 – 0.5 Hz |
| Movimento leve (fidgeting) | 0.5 – 2 Hz |
| Caminhada | 1 – 3 Hz |
| Gesto rápido | 3 – 10 Hz |
| Ruído elétrico / interferência | > 10 Hz |

O filtro Butterworth passa-baixa com corte em 2-5 Hz remove o ruído de alta frequência
e preserva as variações causadas por humanos.

---

## Referências acadêmicas principais

1. **Halperin et al. (2011)** — "Tool Release: Gathering 802.11n Traces with Channel State Information" — primeiro paper a demonstrar CSI para sensing
2. **Wang et al. (2014)** — "CARM: Compressive Sensing based Activity Recognition in Multi-Modal Fusion" — 96% de acurácia
3. **Liu et al. (2015)** — "Tracking Vital Signs during Sleep Leveraging Off-the-Shelf WiFi" — detecção de respiração via CSI
4. **Zhao et al. (2018)** — "RF-Based 3D Skeletons" — MIT, estimativa de pose corporal sem câmera
5. **Yang et al. (2023)** — "SenseFi: A Library and Benchmark for Sensing using WiFi CSI" — estado da arte com datasets públicos
