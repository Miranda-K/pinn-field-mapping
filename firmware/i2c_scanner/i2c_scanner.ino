// Arduino IDE code
// I2C scanner: wiring check for the XIAO ESP32-S3.
// Lists every I2C address that answers, every 2 s, at 115200 baud.
// Expected: 0x0C = MLX90393 (Adafruit 4022 default), 0x40 = INA219 (default).
#include <Wire.h>

void setup() {
  Serial.begin(115200);
  while (!Serial) delay(10);
  Wire.begin(5, 6);   // GPIO5 = D4 = SDA, GPIO6 = D5 = SCL
}

void loop() {
  int found = 0;
  for (byte addr = 1; addr < 127; addr++) {
    Wire.beginTransmission(addr);
    if (Wire.endTransmission() == 0) {
      Serial.printf("Found device at 0x%02X\n", addr);
      found++;
    }
  }
  if (found == 0) Serial.println("Nothing found");
  Serial.println("---");
  delay(2000);
}