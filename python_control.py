import time
import requests
import serial

# --- CONFIGURATION ---
ARDUINO_PORT = "/dev/cu.usbserial-A5069RR4"  # Your verified Mac port
BAUD_RATE = 115200
STELLARIUM_URL = "http://localhost:8090/api/objects/info"

def get_stellarium_coordinates():
    """Queries Stellarium's API endpoint for current object horizontal angles."""
    try:
        response = requests.get(
            STELLARIUM_URL, params={"format": "json"}, timeout=1
        )
        if response.status_code == 200 and response.json():
            data = response.json()
            return data.get("azimuth", None), data.get("altitude", None)
    except requests.exceptions.RequestException:
        print("[API Error] Cannot reach Stellarium. Is Remote Control server ON?")
    return None, None

def main():
    print(f"Connecting to Arduino on {ARDUINO_PORT}...")
    try:
        # Step 1: Initialize the serial object configuration
        arduino = serial.Serial()
        arduino.port = ARDUINO_PORT
        arduino.baudrate = BAUD_RATE
        arduino.timeout = 1
        
        # Step 2: Open the connection port cleanly
        arduino.open()
        
        # Step 3: MAC DRIVER KICK - Manually clamp control lines high 
        # This tells the CH340 chip to stop resetting and exit the bootloader loop
        arduino.dtr = True
        arduino.rts = True
        
        # Step 4: Settle window - Let the Uno wake up fully into listening mode
        print("Waiting for Arduino bootloader to settle...")
        time.sleep(4)  
        print("Connected successfully!")
        
    except Exception as e:
        print(f"[Fatal] Could not open serial port: {e}")
        return

    print("Tracking active. Select an object in Stellarium...")

    try:
        while True:
            az, alt = get_stellarium_coordinates()

            if az is not None and alt is not None:
                az, alt = int(az), int(alt)

                # 180° Servo Flip Logic
                if 0 <= az <= 180:
                    servo_az = az
                    servo_alt = max(0, min(alt, 90))
                else:
                    servo_az = az - 180
                    servo_alt = 180 - alt

                # Enforce physical 180-degree motor boundaries
                servo_az = max(0, min(servo_az, 180))
                servo_alt = max(0, min(servo_alt, 180))

                # Create the string data packet package
                payload = f"{servo_az},{servo_alt}\n"
                
                # Convert to raw bytes, push to USB, and force clear the Mac memory buffer
                arduino.write(payload.encode("utf-8"))
                arduino.flush() 
                
                print(f"--> Pushing to USB -> Azimuth: {servo_az}°, Altitude: {servo_alt}°")

            time.sleep(0.5)

    except KeyboardInterrupt:
        print("\nStopping tracker...")
    finally:
        arduino.close()
        print("Serial port safely released.")

if __name__ == "__main__":
    main()
