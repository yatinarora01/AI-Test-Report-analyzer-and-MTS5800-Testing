import socket
import time

class SCPISessionManager:
    def __init__(self):
        self.sessions = {}

    def connect(self, ip, port):
        key = f"{ip}:{port}"

        if key in self.sessions:
            return self.sessions[key]

        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(8)
        s.connect((ip, int(port)))

        # Take remote control depending on port
        if str(port) == "8000":
            s.sendall(b"*REM\n")
        elif str(port) == "8002":
            s.sendall(b"*REM FULL\n")

        time.sleep(0.5)
        self.sessions[key] = s
        return s

    def send(self, ip, port, command):
        sock = self.connect(ip, port)

        sock.sendall((command + "\n").encode())

        if "?" in command:
            time.sleep(0.4)
            return sock.recv(4096).decode(errors="ignore").strip()
        else:
            return "OK"

    def close(self, ip, port):
        key = f"{ip}:{port}"
        if key in self.sessions:
            self.sessions[key].close()
            del self.sessions[key]
