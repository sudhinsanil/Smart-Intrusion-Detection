from scapy.all import IP, TCP
from sids.flow_tracker import FlowTracker

tracker = FlowTracker()

packet1 = (
    IP(src="192.168.1.5", dst="93.184.216.34")
    / TCP(sport=51000, dport=443, flags="S")
)

packet2 = (
    IP(src="93.184.216.34", dst="192.168.1.5")
    / TCP(sport=443, dport=51000, flags="SA")
)

tracker.process_packet(packet1)
tracker.process_packet(packet2)

print("Active flows before expiration:", len(tracker.flows))

# Use a simulated time 6 seconds after the last packet
last_packet_time = list(tracker.flows.values())[0]["last_time"]

expired = tracker.get_expired_flows(
    
    current_time=last_packet_time + 6
)

print("Expired flows:", len(expired))
print("Active flows after expiration:", len(tracker.flows))

if expired:
    print("Features calculated:", len(expired[0]["features"]))