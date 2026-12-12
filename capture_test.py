
from scapy.all import sniff, IP, IPv6, TCP, UDP


def packet_callback(packet):

    # Check whether the packet contains IPv4
    if IP in packet:
        source = packet[IP].src
        destination = packet[IP].dst

    # Check whether the packet contains IPv6
    elif IPv6 in packet:
        source = packet[IPv6].src
        destination = packet[IPv6].dst

    else:
        return

    # Check whether it is TCP or UDP
    if TCP in packet:
        protocol = "TCP"
        source_port = packet[TCP].sport
        destination_port = packet[TCP].dport

    elif UDP in packet:
        protocol = "UDP"
        source_port = packet[UDP].sport
        destination_port = packet[UDP].dport

    else:
        return

    print("\n---------- PACKET CAPTURED ----------")

    print("Source IP:", source)
    print("Destination IP:", destination)

    print("Protocol:", protocol)

    print("Source port:", source_port)
    print("Destination port:", destination_port)

    print("Packet size:", len(packet))


print("Starting packet capture...")
print("Press CTRL + C to stop.")

sniff(
    prn=packet_callback,
    store=False
)
