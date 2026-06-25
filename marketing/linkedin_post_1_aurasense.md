# LinkedIn Post 1 — AuraSense + Engenharia Elétrica × Ciência da Computação

---

## VERSÃO COMPLETA (1.300 caracteres aprox.)

---

**Você sabia que seu corpo é um obstáculo eletromagnético?**

A 2.4 GHz, ondas WiFi interagem com o corpo humano de forma previsível e mensurável — absorção, reflexão, difração. Cada posição, cada respiração, cada movimento cria um padrão único no campo eletromagnético do ambiente.

Isso é a base do WiFi Sensing — e construí um sistema completo do zero para explorar esse conceito como portfólio de pesquisa aplicada.

🔬 **AuraSense** — detecção de presença humana usando o WiFi que já existe no seu ambiente. Sem câmeras. Sem microfones. Sem hardware extra (por agora).

**O pipeline:**
→ Captura de sinal RSSI via netsh Windows (2 Hz, 4 métricas)
→ Filtro Butterworth lowpass (isola 0.1–2 Hz, faixa do corpo humano)
→ Extração de 35 features (estatísticas, espectrais via FFT, temporais)
→ Random Forest com StandardScaler pipeline
→ **91.7% de acurácia em dados reais coletados no meu apartamento**

Mas o mais interessante não é a acurácia. É o que aprendi no processo.

---

**Por que Engenharia Elétrica e Ciência da Computação são inseparáveis aqui:**

Quando o modelo falhou na primeira versão, o bug estava na camada de normalização de sinal — o IQR (algoritmo estatístico) calculava quartis de dados com distribuição bimodal e destruía a variação legítima do sinal antes de qualquer ML. Para diagnosticar isso, precisei de teoria de distribuições estatísticas, de conhecimento de processamento digital de sinais E de debugging de pipeline ML ao mesmo tempo.

Não existe "o software faz isso" ou "o hardware faz aquilo". Existe: a física do canal define quais frequências têm informação. A teoria de filtros define como isolá-las. O feature engineering define o que extrair. O modelo define como classificar.

Retire qualquer uma dessas camadas e o sistema não existe.

---

**Aplicações que a literatura já demonstrou com hardware mais avançado (ESP32, Intel 5300):**

📍 Monitoramento de idosos — detecção de queda com 98% de acurácia
🏠 Automação residencial sem sensores extras (ocupação de sala → HVAC)
🏥 Frequência respiratória e cardíaca sem contato físico
🔒 Detecção de intrusão com privacidade preservada (sem câmeras)
🏙️ Contagem de ocupação em espaços públicos (cidades inteligentes)
🚶 Reconhecimento de atividade física: 96% em 7 categorias (paper MIT, 2014)

O próximo passo neste projeto: 2× ESP32 (~R$80) → CSI com 52 subportadoras × 100 Hz. A troca é 1 linha de código. O pipeline inteiro já está pronto para receber CSI.

---

**Links:**
🔗 GitHub: github.com/Yuri-Fernando/AuraSense
📄 Docs: teoria de OFDM, filtros digitais, referências acadêmicas incluídas

---

💬 **Discussão:**
Você vê Engenharia Elétrica e Ciência da Computação como áreas separadas? Na minha experiência, quanto mais você avança em qualquer uma, mais você precisa da outra. Sistemas embarcados viram ML na borda. Processamento de sinais virou deep learning. Comunicações viraram redes neurais definidas por software.

Onde você vê essa convergência no seu trabalho? Comenta aqui 👇

---

#WiFiSensing #EngenhariaElétrica #MachineLearning #Python #IoT #SignalProcessing #PortfolioTech #IA #ESP32 #DataScience

---

## VERSÃO CURTA (para teste A/B — ~700 caracteres)

---

**Meu WiFi detecta quando estou em casa. Eu construí isso.**

Sinal WiFi + corpo humano + filtros digitais + Random Forest = 91.7% de acurácia detectando movimento — sem câmeras, sem sensores, sem hardware extra.

Isso é WiFi Sensing. E é onde Engenharia Elétrica e Ciência da Computação se tornam indistinguíveis:

A física do canal (EE) define quais frequências do corpo humano (0.1–2 Hz) contêm informação.
O filtro Butterworth (EE/DSP) isola essa faixa.
A extração de features (CS) transforma o sinal em representação que o modelo entende.
O Random Forest (CS/ML) classifica.

Retire qualquer camada: o sistema para de funcionar.

🔗 Código aberto: github.com/Yuri-Fernando/AuraSense

Onde você vê EE e CS se fundindo no seu trabalho? 👇

#EngenhariaElétrica #MachineLearning #WiFiSensing #IoT #Python
