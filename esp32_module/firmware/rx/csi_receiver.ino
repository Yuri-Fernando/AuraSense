/**
 * AuraSense — Firmware RX (Receptor CSI)
 * ESP32 #2 — recebe pacotes e extrai Channel State Information
 *
 * Saída via Serial USB no formato CSV:
 *   timestamp,amp_0,phase_0,amp_1,phase_1,...,amp_51,phase_51
 *
 * O Python lê esta serial via ESP32CSICollector (src/collection/esp32_collector.py)
 *
 * STATUS: MÓDULO FUTURO — pronto para gravar quando o hardware chegar
 */

#include <WiFi.h>
#include "esp_wifi.h"

// ============================================================
// CONFIGURAÇÃO
// ============================================================
const char* AP_SSID     = "AuraSense_Network";
const char* AP_PASSWORD = "aurasense2024";
const int   N_SUBCARRIERS = 52;
// ============================================================

// Buffer CSI
static int8_t csi_buffer[128];

void wifi_csi_callback(void* ctx, wifi_csi_info_t* data) {
  if (data == NULL || data->buf == NULL) return;

  // Timestamp
  Serial.print(millis());

  // Extrai amplitude e fase de cada subportadora
  // O ESP32 retorna CSI como pares (I, Q) de int8
  int8_t* csi = data->buf;
  int valid_subcarriers = min(data->len / 2, N_SUBCARRIERS);

  for (int i = 0; i < valid_subcarriers; i++) {
    int8_t imag = csi[2 * i];
    int8_t real = csi[2 * i + 1];

    float amp   = sqrt((float)(real * real + imag * imag));
    float phase = atan2((float)imag, (float)real);

    Serial.print(",");
    Serial.print(amp, 4);
    Serial.print(",");
    Serial.print(phase, 4);
  }

  Serial.println();
}

void setup() {
  Serial.begin(115200);
  Serial.println("[RX] AuraSense Receiver iniciando...");

  // Cria AP para o TX se conectar
  WiFi.softAP(AP_SSID, AP_PASSWORD);
  Serial.print("[RX] AP criado. IP: ");
  Serial.println(WiFi.softAPIP());

  // Configura callback CSI
  esp_wifi_set_csi(true);
  esp_wifi_set_csi_rx_cb(wifi_csi_callback, NULL);

  wifi_csi_config_t csi_config = {
    .lltf_en           = true,
    .htltf_en          = true,
    .stbc_htltf2_en    = true,
    .ltf_merge_en      = true,
    .channel_filter_en = false,
    .manu_scale        = false,
    .shift             = false,
  };
  esp_wifi_set_csi_config(&csi_config);

  Serial.println("[RX] CSI ativo. Aguardando pacotes do TX...");
  Serial.println("[RX] Formato: timestamp,amp_0,phase_0,...,amp_51,phase_51");
}

void loop() {
  // Processamento acontece via callback — loop fica livre
  delay(10);
}
