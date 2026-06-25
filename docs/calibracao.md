# AuraSense — Guia de Calibração

## Por que calibrar é crítico

O sinal WiFi varia com:
- Temperatura (deriva térmica do hardware)
- Outros dispositivos WiFi no ambiente
- Mobília e layout do espaço
- Hora do dia (interferência varia com uso da rede)

Um modelo treinado em uma sessão pode ter performance ruim em outra se não houver calibração.

---

## Protocolo de calibração recomendado

### Antes de cada sessão de coleta:

1. **Espere 5 minutos** após ligar o ESP32 / abrir o Python (estabilização térmica)
2. **Colete 2 minutos de sinal vazio** (ambiente sem pessoas, portas fechadas)
3. **Verifique a variância** do sinal vazio — deve ser baixa e estável
4. Se a variância estiver alta, verifique:
   - Outros APs WiFi na área (use `netsh wlan show networks` / `iwconfig`)
   - Ventilador ou ar-condicionado vibratório próximo
   - Microondas ou cordless phone ligado (2.4 GHz!)

### Posicionamento dos dispositivos:

```
Parede ←───── 1-3m ──────→ Área de detecção ←──── 1-3m ────→ Parede
              [ESP32 TX]                              [ESP32 RX / PC]
```

- Mantenha TX e RX na mesma altura (nível da cintura é bom)
- Evite apontar diretamente um para o outro sem espaço intermediário
- A **pessoa deve ficar entre TX e RX** (não ao lado)
- Distância mínima de 0.5m de qualquer ESP32

### Com RSSI (sem ESP32):

- Fique próximo ao roteador (mesma sala)
- Colete com a sala vazia e depois com você dentro
- Não espere resultados muito precisos — foco é aprender o pipeline

---

## Sinais de que a calibração falhou

| Sintoma | Causa provável |
|---------|---------------|
| Variância alta com sala vazia | Interferência ou outro dispositivo em movimento |
| Modelo classifica "person" quando vazio | Threshold muito baixo ou dados vazios ruins |
| Sinal constante sem variação | Hardware em modo baixo consumo, adaptador WiFi dormindo |
| Resultados erráticos | Mudança de posição dos dispositivos entre treino e inferência |

---

## Re-treinamento vs calibração rápida

**Calibração rápida (5 min):**
- Coletar novamente o sinal vazio
- Recalibrar o `ThresholdDetector.calibrate(empty_signal)`
- Não requer re-treinar o Random Forest

**Re-treinamento completo (30-60 min):**
- Quando o ambiente muda (reforma, móveis novos, mudou de cômodo)
- Quando o hardware muda (novo roteador, ESP32 em posição diferente)
- Quando a performance cai significativamente
