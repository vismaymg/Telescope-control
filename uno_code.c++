#include <Servo.h>

#define AZIMUTH_PIN 9   // Pan / Horizontal Servo
#define ALTITUDE_PIN 10 // Tilt / Vertical Servo

Servo azServo;
Servo altServo;

void setup() {
  // Initialize Serial port matching Python's baud rate
  Serial.begin(115200); 
  
  azServo.attach(AZIMUTH_PIN);
  altServo.attach(ALTITUDE_PIN);
  
  // Return to a known safe startup baseline position
  azServo.write(90);
  altServo.write(0);
}

void loop() {
  // Keep checking if bytes are sitting in the serial buffer
  if (Serial.available() > 0) {
    // Read the incoming characters up until the newline marker '\n'
    String data = Serial.readStringUntil('\n');
    
    // Locate our delimiter character
    int commaIndex = data.indexOf(',');
    
    // Ensure we have a valid split index
    if (commaIndex > 0) {
      // Split the single message string into two target fragments
      String azStr = data.substring(0, commaIndex);
      String altStr = data.substring(commaIndex + 1);
      
      // Transform string characters into workable integers
      int azAngle = azStr.toInt();
      int altAngle = altStr.toInt();
      
      // Hardware Safeguard: Enforce 0-180 physical servo rotation limits
      azAngle = constrain(azAngle, 0, 180);
      altAngle = constrain(altAngle, 0, 180);
      
      // Direct the physical pulse-width to motors
      azServo.write(azAngle);
      altServo.write(altAngle);
    }
  }
}
