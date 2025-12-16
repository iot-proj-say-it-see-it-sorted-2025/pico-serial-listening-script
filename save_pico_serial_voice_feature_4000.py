import serial
import re

SERIAL_PORT = "/dev/tty.usbmodem1101"
BAUD_RATE = 115200
OUTPUT_FILE = "voice_data.txt"

START_MARK = "---VOICE_DATA_START---"
END_MARK = "---VOICE_DATA_END---"

# for float
float_pattern = re.compile(r"[-+]?\d*\.?\d+(?:[eE][-+]?\d+)?")


def save_serial_data():
    ser = serial.Serial(SERIAL_PORT, BAUD_RATE, timeout=0.1)
    print(f"connected to {SERIAL_PORT}")
    print("waiting for START label of voice data...")

    buffer = ""
    recording = False
    count = 0

    with open(OUTPUT_FILE, "w") as f:
        while True:
            chunk = ser.read(1024).decode("utf-8", errors="ignore")
            if not chunk:
                continue

            print(chunk, end="", flush=True)
            buffer += chunk

            if not recording:
                if START_MARK in buffer:
                    buffer = buffer.split(START_MARK, 1)[1]
                    recording = True
                    print(">>> start to record voice feature")
                else:
                    buffer = buffer[-200:]
                continue

            # recognizing END_MARK
            if END_MARK in buffer:
                data_part, _ = buffer.split(END_MARK, 1)
                nums = float_pattern.findall(data_part)
                for n in nums:
                    f.write(n + ",\n")
                    count += 1
                print(f"<<< voice feature recorded, total: {count}")

            parts = buffer.split(",")

            # last one may be imcomplete
            buffer = parts[-1]

            for p in parts[:-1]:
                p = p.strip()
                if not p:
                    continue
                if float_pattern.fullmatch(p):
                    f.write(p + ",\n")
                    count += 1

            if count % 100 == 0 and count > 0:
                print(f"recorded {count}")

    ser.close()


if __name__ == "__main__":
    save_serial_data()
