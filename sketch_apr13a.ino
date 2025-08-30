#include <Wire.h>
#include <LiquidCrystal_I2C.h>

LiquidCrystal_I2C lcd(0x27, 16, 2);  

const int ir1 =12 ;
const int ir2 =27;
 
unsigned long t1 = 0, t2 = 0;
float distance = 0.20;
float speedLimit = 1.0;

String plateText = "";
bool waitingForPlate = false;

void setup() {
  Serial.begin(115200);
  pinMode(ir1, INPUT);
  pinMode(ir2, INPUT);

  lcd.init();
  lcd.backlight();
  lcd.setCursor(0, 0);
  lcd.print("Speed Detector");
  delay(2000);
  lcd.clear();
}

void loop() {
  checkSpeed();

  if (Serial.available()) {
    char c = Serial.read();
    if (c == '\n') {
      lcd.clear();
      lcd.setCursor(0, 0);
      lcd.print("Plate No:");
      lcd.setCursor(0, 1);
      lcd.print(plateText);

      Serial.print("Received Plate: ");
      Serial.println(plateText);

      plateText = "";
      waitingForPlate = false;
    } else {
      plateText += c;
    }
  }
}

void checkSpeed() {
  if (digitalRead(ir1) == LOW) {
    t1 = millis();
    while (digitalRead(ir1) == LOW);
  }

  if (digitalRead(ir2) == LOW) {
    t2 = millis();
    while (digitalRead(ir2) == LOW);

    float timeDiff = (t2 - t1) / 1000.0;
    if (timeDiff > 0) {
      float speed = (distance / timeDiff) * 3.6;

      Serial.print("Speed: ");
      Serial.print(speed);
      Serial.println(" km/h");

      if (speed > speedLimit && !waitingForPlate) {
        Serial.println("capture"); // Triggers OCR on PC
        lcd.clear();
        lcd.setCursor(0, 0);
        lcd.print("Overspeed!");
        lcd.setCursor(0, 1);
        lcd.print(speed);
        lcd.print(" km/h");
        delay(2000);
        lcd.clear();

        waitingForPlate = true;
      }
    }
  }
}
