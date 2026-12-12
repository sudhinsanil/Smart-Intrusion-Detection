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

# Get the flow we created
flow = list(tracker.flows.values())[0]

# Calculate all 39 features
features = tracker.calculate_features(flow)

print("Total features:", len(features))

print("\n---------- CALCULATED FEATURES ----------")

for name, value in features.items():
    print(name, ":", value)