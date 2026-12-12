
from sids.predictor import load_model, predict_flow


# Load the saved model
model = load_model()

print("Saved model loaded successfully!")


# Create one example network flow
sample_flow = {
    "flow_duration": 1200,
    "total_fwd_packets": 5,
    "total_backward_packets": 3,
    "total_length_of_fwd_packets": 500,
    "total_length_of_bwd_packets": 300,
    "fwd_packet_length_max": 150,
    "fwd_packet_length_min": 50,
    "fwd_packet_length_mean": 100,
    "fwd_packet_length_std": 40,
    "bwd_packet_length_max": 120,
    "bwd_packet_length_min": 60,
    "bwd_packet_length_mean": 90,
    "bwd_packet_length_std": 30,
    "flow_bytes_s": 666.67,
    "flow_packets_s": 6.67,
    "flow_iat_mean": 200,
    "flow_iat_std": 50,
    "flow_iat_max": 300,
    "flow_iat_min": 100,
    "fwd_iat_total": 800,
    "fwd_iat_mean": 200,
    "fwd_iat_std": 50,
    "fwd_iat_max": 300,
    "fwd_iat_min": 100,
    "bwd_iat_total": 400,
    "bwd_iat_mean": 200,
    "bwd_iat_std": 50,
    "bwd_iat_max": 250,
    "bwd_iat_min": 150,
    "fin_flag_count": 0,
    "syn_flag_count": 1,
    "rst_flag_count": 0,
    "psh_flag_count": 2,
    "ack_flag_count": 4,
    "urg_flag_count": 0,
    "down_up_ratio": 0.6,
    "average_packet_size": 100,
    "avg_fwd_segment_size": 100,
    "avg_bwd_segment_size": 90
}


# Make prediction
result = predict_flow(model, sample_flow)


# Display result
print("\n---------- PREDICTION RESULT ----------")

print("Predicted class:", result["prediction"])

print("\nClass probabilities:")

for class_name, probability in result["confidence"].items():
    print(f"{class_name}: {probability:.4f}")
