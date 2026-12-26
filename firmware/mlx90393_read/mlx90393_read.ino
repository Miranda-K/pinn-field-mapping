// Reads the MLX90393 magnetometer and prints CSV rows (time in ms, then X, Y, Z in
// microtesla) at 115200 baud, waiting 0.2 s between reads. Wiring: VIN -> 3V3, GND -> GND, SDA -> D4, SCL -> D3.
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
  Serial.println("t_ms,x_uT,y_uT,z_uT");
}

void loop() {
  float x, y, z;
  unsigned long t_ms = millis();          // time since boot, taken just before the read
  if (sensor.readData(&x, &y, &z)) {
    // 2 decimals: the sensor's steps are ~0.15 uT (X, Y), so 1 decimal rounds too coarsely
    Serial.printf("%lu,%.2f,%.2f,%.2f\n", t_ms, x, y, z);
  }
  delay(200);
}

