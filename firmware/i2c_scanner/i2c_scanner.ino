// I2C scanner: wiring check for the XIAO ESP32-S3.
// Lists every I2C address that answers, every 2 s, at 115200 baud.
// SDA = D4 (GPIO5), SCL = D3 (GPIO4).
// Found (2026-12-22): MLX90393 answers at 0x18, not the 0x0C in Adafruit's examples.



#include <Wire.h>

const int pins[]  = {1, 2, 3, 4, 5, 6, 43, 44, 7, 8, 9};   // GPIO numbers
const char* names[] = {"D0","D1","D2","D3","D4","D5","D6","D7","D8","D9","D10"};

void setup() {
  Serial.begin(115200);
  while (!Serial) delay(10);
}

void loop() {
  int hits = 0;
  for (int s = 0; s < 11; s++) {
    for (int c = 0; c < 11; c++) {
      if (s == c) continue;
      Wire.begin(pins[s], pins[c], 50000);
      for (byte a = 1; a < 127; a++) {
        Wire.beginTransmission(a);
        if (Wire.endTransmission() == 0) {
          Serial.printf("Found 0x%02X with SDA=%s SCL=%s\n", a, names[s], names[c]);
          hits++;
        }
      }
      Wire.end();
    }
  }
  if (hits == 0) Serial.println("Nothing on any pin pair");
  Serial.println("---");
  delay(3000);
}


