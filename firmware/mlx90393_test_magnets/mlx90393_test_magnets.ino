#include <Wire.h>
#include <Adafruit_MLX90393.h>

Adafruit_MLX90393 sensor;

void setup() {
  Serial.begin(115200);
  while (!Serial) delay(10);
  Wire.begin(5, 4);                       // SDA = D4, SCL = D3
  if (!sensor.begin_I2C(0x18, &Wire)) { Serial.println("Sensor not found"); while (1) delay(10); }
  sensor.setGain(MLX90393_GAIN_1X);
  sensor.setOversampling(MLX90393_OSR_3);
  sensor.setFilter(MLX90393_FILTER_5);
  Serial.println("label,Bx_uT,By_uT,Bz_uT,sdx,sdy,sdz");
}

void loop() {
  if (!Serial.available()) return;
  String label = Serial.readStringUntil('\n'); label.trim();
  const int N = 64;
  double s[3] = {0}, q[3] = {0};
  for (int i = 0; i < N; i++) {
    float v[3];
    while (!sensor.readData(&v[0], &v[1], &v[2])) {}
    for (int k = 0; k < 3; k++) { s[k] += v[k]; q[k] += v[k] * v[k]; }
  }
  double m[3], sd[3];
  for (int k = 0; k < 3; k++) { m[k] = s[k] / N; sd[k] = sqrt(q[k] / N - m[k] * m[k]); }
  Serial.printf("%s,%.2f,%.2f,%.2f,%.2f,%.2f,%.2f\n",
                label.c_str(), m[0], m[1], m[2], sd[0], sd[1], sd[2]);
}