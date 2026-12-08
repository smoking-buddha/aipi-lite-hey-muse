# Adds a Wi-Fi network to a Muse gadget over USB.
# Usage:  python add-wifi.py COM5   (use your own port; the script asks if you leave it out)
import sys, time
import serial

port = sys.argv[1] if len(sys.argv) > 1 else input("Serial port (for example COM5): ").strip()
name = input("Wi-Fi name (exactly as shown on your phone): ")
password = input("Wi-Fi password: ")

ser = serial.Serial()
ser.port = port
ser.baudrate = 115200
ser.timeout = 0.2
ser.dtr = False   # don't restart the device when the port opens
ser.rts = False
ser.open()
time.sleep(1.0)
ser.reset_input_buffer()


def send(line):
    ser.write((line + "\n").encode("utf-8"))
    ser.flush()
    time.sleep(0.8)


def show(seconds):
    end = time.time() + seconds
    buf = b""
    last_hb = ""
    while time.time() < end:
        buf += ser.read(4096)
        while b"\n" in buf:
            raw, buf = buf.split(b"\n", 1)
            text = raw.decode("utf-8", "replace").strip()
            if not text:
                continue
            if "link.heartbeat" in text:
                last_hb = text
            else:
                print("  " + text)
    return last_hb


send(">wifi.ssid=" + name)
send(">wifi.pass=" + password)
send(">wifi.connect")
print("Sent. Waiting 25 seconds for it to join...")
hb = show(25)
send(">status")
hb = show(6) or hb
if hb:
    print("Last heartbeat: " + hb)
    print("RESULT: " + ("Wi-Fi is UP" if "wifi=up" in hb else "Wi-Fi is NOT up yet"))
else:
    print("No heartbeat seen. Check the port and that miniterm is closed.")
ser.close()
