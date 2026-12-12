from scapy.all import IP, TCP

from sids.flow_tracker import FlowTracker
from sids.detection import DetectionEngine

tracker = FlowTracker()
engine = DetectionEngine()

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

last_packet_time = list(tracker.flows.values())[0]["last_time"]

expired = tracker.get_expired_flows(
    current_time=last_packet_time + 6
)

results = engine.analyse_expired_flows(expired)

for result in results:

    print("\n---------- DETECTION RESULT ----------")

    print("Prediction:", result["prediction"])

    print("\nConfidence:")

    for class_name, probability in result["confidence"].items():
        print(class_name, ":", round(probability * 100, 2), "%")