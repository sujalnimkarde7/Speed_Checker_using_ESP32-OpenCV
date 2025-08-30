import cv2
import easyocr
import time
from collections import Counter
import os
import serial

# --- Configuration ---
LANGUAGES = ['en']
CAPTURE_DURATION = 3.0  # Seconds
OUTPUT_FILENAME = "detected_text.txt"
FONT = cv2.FONT_HERSHEY_SIMPLEX
FONT_SCALE = 0.7
FONT_THICKNESS = 2
TEXT_COLOR = (0, 255, 0)
INFO_COLOR = (255, 255, 255)
BOX_COLOR = (0, 0, 255)

# --- EasyOCR Initialization ---
print("Initializing OCR...")
reader = easyocr.Reader(LANGUAGES, gpu=False)

# --- Serial Initialization ---
print("Connecting to ESP32...")
try:
    esp = serial.Serial('COM9', 115200, timeout=1)
    time.sleep(2)
    print("Connected to ESP32")
except serial.SerialException as e:
    print(f"[ERROR] Could not connect to ESP32: {e}")
    exit()

# --- Camera Initialization ---
cap = cv2.VideoCapture(0)
if not cap.isOpened():
    print("Error: Webcam not found.")
    esp.close()
    exit()

# --- OCR Helper ---
def save_text(text_to_save, filename):
    try:
        with open(filename, "w", encoding="utf-8") as f:
            f.write(text_to_save)
        print(f"[+] Saved: {text_to_save}")
        return True
    except Exception as e:
        print(f"[!] Error saving text: {e}")
        return False

def read_and_send_plate():
    try:
        with open(OUTPUT_FILENAME, 'r') as f:
            plate = f.read().strip()
        if plate:
            print(f"[>] Sending to ESP: {plate}")
            esp.write((plate + '\n').encode())
            os.remove(OUTPUT_FILENAME)
            print("[✓] File deleted after sending.")
    except Exception as e:
        print(f"[!] Error during send/delete: {e}")

# --- Main Loop ---
print("OCR System Ready. Waiting for 'capture' command from ESP...\n")

try:
    while True:
        if esp.in_waiting:
            cmd = esp.readline().decode().strip().lower()
            if cmd == "capture":
                print("\n[🔔] Capture command received from ESP32.")
                print("[📸] Starting OCR for {:.1f} seconds...".format(CAPTURE_DURATION))

                start_time = time.time()
                detected_texts = []

                while time.time() - start_time < CAPTURE_DURATION:
                    ret, frame = cap.read()
                    if not ret:
                        print("[!] Frame capture failed.")
                        break
                    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                    results = reader.readtext(gray, detail=0)

                    for text in results:
                        cleaned = text.strip().upper()
                        if cleaned:
                            detected_texts.append(cleaned)

                if detected_texts:
                    most_common = Counter(detected_texts).most_common(1)[0][0]
                    print(f"[✔] Detected plate: {most_common}")
                    if save_text(most_common, OUTPUT_FILENAME):
                        read_and_send_plate()
                else:
                    print("[✘] No text detected.")
            else:
                print(f"[?] Unknown command from ESP: {cmd}")

        # Live preview window
        ret, frame = cap.read()
        if ret:
            cv2.putText(frame, "Waiting for ESP32...", (10, 30), FONT, FONT_SCALE, INFO_COLOR, FONT_THICKNESS)
            cv2.imshow("OCR Preview", frame)
            if cv2.waitKey(1) & 0xFF == ord('q'):
                print("Exiting...")
                break

except KeyboardInterrupt:
    print("\n[INFO] Interrupted by user.")

finally:
    cap.release()
    cv2.destroyAllWindows()
    esp.close()
    print("Resources released. Goodbye!") 