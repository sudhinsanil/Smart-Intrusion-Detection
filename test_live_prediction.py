from sids.flow_tracker import FlowTracker
from sids.predictor import load_model, predict_flow
from scapy.all import IP, TCP

# Load our trained model
model = load_model()

# Create flow tracker
tracker = FlowTracker()

# Create two example packets
packet1 = (
    IP(src="192.168.1.5", dst="93.184.216.34")
    / TCP(sport=51000, dport=443, flags="S")
)

packet2 = (
    IP(src="93.184.216.34", dst="192.168.1.5")
    / TCP(sport=443, dport=51000, flags="SA")
)

# Add packets to the tracker
tracker.process_packet(packet1)
tracker.process_packet(packet2)

# Get the flow
flow = list(tracker.flows.values())[0]

# Calculate features
features = tracker.calculate_features(flow)

# Ask the model for a prediction
result = predict_flow(model, features)

print("\n---------- INTRUSION DETECTION RESULT ----------")

print("Prediction:", result["prediction"])

print("\nConfidence:")
for class_name, probability in result["confidence"].items():
    print(class_name, ":", round(probability * 100, 2), "%")