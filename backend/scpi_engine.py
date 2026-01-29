import socket
import time

def connect(ip, port):
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.settimeout(15)
    sock.connect((ip, int(port)))
    return sock

def send(sock, cmd):
    sock.sendall((cmd + "\n").encode())
    time.sleep(1)
    try:
        return sock.recv(65535).decode(errors="ignore").strip()
    except:
        return "OK"

def run_workflow(ip, port, commands, min_wait=120):
    sock = connect(ip, port)
    log = []

    for cmd in commands:
        resp = send(sock, cmd)
        log.append(f">>> {cmd}\n{resp}\n")

        if ":SYST:APPL:LAUNch" in cmd:
            log.append("⏳ Waiting 30s for app launch...\n")
            time.sleep(30)

    log.append(f"\n⏳ Enforcing minimum wait of {min_wait} seconds...\n")
    time.sleep(min_wait)

    sock.close()
    return "\n".join(log)
