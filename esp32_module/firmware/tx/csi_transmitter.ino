/**
 * AuraSense — Firmware TX (Transmissor)
 * ESP32 #1 — envia pacotes UDP continuamente para o receptor
 *
 * Baseado no ESP32 CSI Toolkit por Abdullah G. Hasan
 * Referência: github.com/ESP32-Musings/ESP32-CSI-Tool
 *
 * STATUS: MÓDULO FUTURO — pronto para gravar quando o hardware chegar
 */

#include <WiFi.h>
#include <WiFiUdp.h>

// ============================================================
// CONFIGURAÇÃO — altere conforme sua rede
// ============================================================
const char* AP_SSID     = "AuraSense_Network";
const char* AP_PASSWORD = "aurasense2024";
const IPAddress RECV_IP(192, 168, 4, 2);  // IP do receptor
const int RECV_PORT     = 5555;
const int TX_INTERVAL_MS = 50;  // 20 pacotes/segundo
// ============================================================

WiFiUDP udp;

void setup() {
  Serial.begin(115200);
  Serial.println("[TX] AuraSense Transmitter iniciando...");

  // Conecta como cliente ao AP do receptor
  // (ou cria o AP aqui e o receptor conecta como cliente — depende da topologia)
  WiFi.begin(AP_SSID, AP_PASSWORD);

  int attempts = 0;
  while (WiFi.status() != WL_CONNECTED && attempts < 20) {
    delay(500);
    Serial.print(".");
    attempts++;
  }

  if (WiFi.status() == WL_CONNECTED) {
    Serial.println("\n[TX] Conectado. Iniciando transmissão...");
    Serial.print("[TX] IP: ");
    Serial.println(WiFi.localIP());
  } else {
    Serial.println("\n[TX] Falha na conexão. Verifique SSID/senha.");
  }
}

void loop() {
  if (WiFi.status() == WL_CONNECTED) {
    // Envia pacote UDP pequeno — o conteúdo não importa,
    // o que importa é o sinal que trafega pelo ar
    udp.beginPacket(RECV_IP, RECV_PORT);
    udp.print("PING");
    udp.endPacket();
  }
  delay(TX_INTERVAL_MS);
}
