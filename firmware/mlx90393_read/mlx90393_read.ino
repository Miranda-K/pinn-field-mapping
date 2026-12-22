// Reads the MLX90393 magnetometer and prints X, Y, Z in microtesla every 0.2 s
// at 115200 baud. Wiring: VIN -> 3V3, GND -> GND, SDA -> D4, SCL -> D3.
// I2C address 0x18 (this board's chip version). Don't use D5: it reads stuck low.




#include <Wire.h>
#include <Adafruit_MLX90393.h>

Adafruit_MLX90393 sensor;

void setup() {
  Serial.begin(115200);
  while (!Serial) delay(10);
  Wire.begin(5, 4);                       // SDA = D4 (GPIO5), SCL = D3 (GPIO4). D5 is stuck low.
  if (!sensor.begin_I2C(0x18, &Wire)) {   // this sensor answers at 0x18
    Serial.println("Sensor not found - check wiring");
    while (1) delay(10);
  }
  sensor.setGain(MLX90393_GAIN_1X);
  sensor.setOversampling(MLX90393_OSR_3);
  sensor.setFilter(MLX90393_FILTER_5);
}

void loop() {
  float x, y, z;
  if (sensor.readData(&x, &y, &z)) {
    Serial.printf("X %.1f  Y %.1f  Z %.1f  uT\n", x, y, z);
  }
  delay(200);
}

