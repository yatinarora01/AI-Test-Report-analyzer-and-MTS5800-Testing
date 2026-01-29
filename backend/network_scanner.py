from scapy.all import ARP, Ether, srp
import socket

def scan_network(network="192.168.1.0/24"):
    devices = []

    arp = ARP(pdst=network)
    ether = Ether(dst="ff:ff:ff:ff:ff:ff")
    packet = ether / arp

    result = srp(packet, timeout=2, verbose=0)[0]

    for sent, received in result:
        ip = received.psrc
        mac = received.hwsrc

        try:
            hostname = socket.gethostbyaddr(ip)[0]
        except:
            hostname = "Unknown Device"

        devices.append({
            "ip": ip,
            "mac": mac,
            "name": hostname
        })

    return devices
