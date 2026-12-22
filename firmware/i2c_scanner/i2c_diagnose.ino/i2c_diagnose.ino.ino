// I2C diagnostic: prints the idle level of SDA/SCL and the error code from
// calling one address. Code 0 = found, 2 = no answer at that address,
// 5 = timeout (a line is stuck low).
// Found (2026-12-22): SCL on D5 idled at 0 with both sensors and a new wire,
// so D5 is held low on this XIAO/breadboard (cause not found yet).
// Moving SCL to D3 freed the bus


#include <Wire.h>

void setup() {
  Serial.begin(115200);
  while (!Serial) delay(10);
}

void loop() {
  // 1. Before I2C starts: the sensor's resistors should hold both lines HIGH
  pinMode(5, INPUT);
  pinMode(4, INPUT);
  delay(5);
  Serial.printf("Idle: SDA(D4)=%d  SCL(D3)=%d   (both should be 1)\n",
                digitalRead(5), digitalRead(4));

  // 2. Call the sensor and print the error code
  Wire.begin(5, 4, 100000);
  Wire.beginTransmission(0x0C);
  int err = Wire.endTransmission();
  Serial.printf("Call 0x0C -> code %d\n", err);
  Wire.end();

  Serial.println("---");
  delay(2000);
}
