# Por que o V1 não funcionou — e o que é realmente possível

---

## Bug 1 — Causa raiz imediata: regex em inglês no Windows PT-BR

O V1 usava expressões regulares para inglês. Seu Windows retorna PT-BR.

| Campo | Regex V1 (procurava) | Output real do seu Windows |
|-------|---------------------|---------------------------|
| Intensidade | `Signal\s*:\s*(\d+)%` | `Sinal                 : 96%` |
| RSSI dBm | não capturava | `Rssi                   : -44` |
| Rx rate | `Receive rate.*Mbps` | `Taxa de recepção (Mbps)    : 144.4` |
| Tx rate | `Transmit rate.*Mbps` | `Taxa de transmissão (Mbps)   : 144.4` |

**Resultado:** todas as regex falharam silenciosamente. Cada sample retornou -80.0 fixo. Linha reta. Nenhuma informação.

**Correção no V2:** regex bilíngue que aceita PT-BR e EN, e captura o campo `Rssi` diretamente em dBm.

---

## Bug 2 — Sinal saturado: você está muito perto do roteador

Após corrigir o bug 1, os dados reais do seu sistema mostraram:

```
RSSI:    -37 a -38 dBm  →  variação de ~2 dBm (ruído normal do hardware)
Signal:  100% flat       →  saturado, adaptador não consegue distinguir qualidade
Rx rate: 144.4 Mbps flat →  MCS máximo, não há motivo para o adaptador reduzir
```

**O problema:** com RSSI de -37 dBm você está essencialmente em linha de visão direta com o roteador. O sinal é tão forte que:
- Uma pessoa passando entre você e o roteador causa atenuação de 1–4 dBm
- Isso leva o RSSI de -37 para -40 dBm
- Mas o adaptador ainda mantém 144.4 Mbps (o limiar de MCS está em ~-70 dBm)
- O driver Windows reporta `Signal: 100%` para qualquer coisa acima de ~-50 dBm

Você está na zona "sempre verde" — qualquer variação de presença humana fica dentro do ruído.

**Para melhorar com RSSI puro:** posicionar o laptop a 4–8m do roteador, com pelo menos uma parede entre eles. RSSI em torno de -60 a -70 dBm é mais sensível a perturbações.

---

## A limitação fundamental — por que detecção real exige mais hardware

Mesmo corrigindo os dois bugs acima, detecção de presença humana com apenas o WiFi do laptop tem uma barreira física intransponível.

### O que o RSSI mede

RSSI é a **energia total** do sinal recebido, colapsada em um único número em dBm. O driver do adaptador calcula isso como média sobre múltiplos pacotes e múltiplas subportadoras.

```
Sinal real (52 subportadoras × amplitude × fase × variação temporal) 
    →→→ RSSI = um único número médio
```

Essa compressão destrói exatamente a informação que contém a assinatura de presença humana.

### Como um corpo humano afeta o sinal WiFi

| Efeito | O que acontece | Visível no RSSI? | Visível no CSI? |
|--------|---------------|-----------------|-----------------|
| Absorção | Corpo absorve 1–5 dBm a 2.4 GHz | ⚠️ Às vezes | ✅ Sempre |
| Multipath novo | Corpo cria novos caminhos de reflexão | ❌ Se cancela | ✅ Visível por subportadora |
| Efeito Doppler | Movimento causa deslocamento de fase | ❌ Invisível | ✅ Visível no espectro |
| Shadowing periódico | Respiração causa variação ~0.2 Hz | ❌ Abaixo do ruído | ✅ Detectável |

### Por que o netsh é lento demais para sensing

Para detectar respiração (0.1–0.5 Hz) → precisa de ≥ 1 Hz de amostragem.  
Para detectar movimento (até 2 Hz) → precisa de ≥ 4 Hz.  
Para detectar padrões finos de CSI → papers usam 100–1000 Hz.

O netsh `show interfaces` leva 0.3–0.5 segundos — máximo real de **~2 Hz**. E o valor retornado já é uma média suavizada pelo driver.

---

## Tabela de capacidades honesta

| Capacidade | RSSI puro (netsh) | RSSI + posição ideal | CSI ESP32 |
|-----------|------------------|---------------------|-----------|
| Parsing funcionando | V2: ✅ | V2: ✅ | ✅ |
| Taxa de amostragem | ~2 Hz | ~2 Hz | 100+ Hz |
| Info por sample | 1 número | 1 número | 104 números |
| Sinal saturado (próx. roteador) | ❌ flat | ⚠️ melhora | ✅ |
| Movimento próximo ao roteador | ⚠️ talvez | ✅ provável | ✅ |
| Pessoa parada no cômodo | ❌ | ❌ | ✅ |
| Detecção de respiração | ❌ | ❌ | ✅ |
| Classificação de atividade | ❌ | ❌ | ✅ |

---

## O que FUNCIONA com o setup atual (após V2)

O pipeline completo **funciona corretamente**:
- ✅ Coleta 4 métricas reais do seu WiFi (RSSI dBm, Signal%, Rx rate, Tx rate)
- ✅ Filtros digitais (Butterworth, Savitzky-Golay) aplicados corretamente
- ✅ 35 features estatísticas/espectrais/temporais extraídas
- ✅ Random Forest treina e avalia com acurácia correta
- ✅ Inferência em tempo real funciona

O que é insuficiente é o **sensor**, não o código.

Isso é provado pelo **backtest sintético** no notebook V2: quando os dados têm as propriedades certas (variância diferente entre classes), o modelo atinge 90%+ de acurácia. O problema é que o RSSI real não gera essa variância.

---

## Próximo passo para detecção real

```
2× ESP32 (~R$80) 
    → firmware em esp32_module/firmware/
    → substituir RSSIScanner por ESP32CSICollector (1 linha no notebook)
    → mesmos filtros, mesmas features, mesmo modelo
    → qualidade de pesquisa publicável
```

Ou como etapa intermediária: posicionar o laptop a 5–8m do roteador com uma parede entre eles e repetir a coleta. RSSI em ~-65 dBm mostra mais variação que em -37 dBm.

---

## Por que este projeto ainda tem valor como portfólio

O valor não está em "detectar pessoas" — está em demonstrar domínio do stack completo:

1. **Diagnóstico de hardware:** identificar que RSSI saturado não tem informação é uma habilidade de engenharia real
2. **Arquitetura escalável:** `DataSource` abstrata permite trocar sensor sem mudar pipeline
3. **Processamento de sinais:** Butterworth, FFT, janelamento temporal, features espectrais
4. **Honestidade técnica:** documentar limitações é mais valioso que afirmar que funciona
5. **Base acadêmica:** pipeline compatível com SenseFi benchmark (publicável com ESP32)

Para nível CPQD/doutorado, a pergunta é sempre: "você entende por que funcionou ou não?"
