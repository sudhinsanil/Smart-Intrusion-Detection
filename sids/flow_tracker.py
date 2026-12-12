
from collections import defaultdict
from scapy.all import IP, IPv6, TCP, UDP
import time
import numpy as np
from config import Config
class FlowTracker:

    def __init__(self):

        # Store all active network flows
        self.flows = {}

    def get_packet_details(self, packet):

        # Extract IP information
        if IP in packet:
            source_ip = packet[IP].src
            destination_ip = packet[IP].dst

        elif IPv6 in packet:
            source_ip = packet[IPv6].src
            destination_ip = packet[IPv6].dst

        else:
            return None

        # Extract transport information
        if TCP in packet:
            protocol = "TCP"
            source_port = packet[TCP].sport
            destination_port = packet[TCP].dport

            flags = packet[TCP].flags

        elif UDP in packet:
            protocol = "UDP"
            source_port = packet[UDP].sport
            destination_port = packet[UDP].dport

            flags = 0

        else:
            return None

        return {
            "source_ip": source_ip,
            "destination_ip": destination_ip,
            "source_port": source_port,
            "destination_port": destination_port,
            "protocol": protocol,
            "flags": flags,
           "packet_length": len(packet[IP]) if IP in packet else len(packet[IPv6]),
            "timestamp": float(packet.time)
        }

    def process_packet(self, packet):

        details = self.get_packet_details(packet)

        if details is None:
            return None

        # Create the five-tuple
        flow_key = (
            details["source_ip"],
            details["destination_ip"],
            details["source_port"],
            details["destination_port"],
            details["protocol"]
        )

        reverse_key = (
            details["destination_ip"],
            details["source_ip"],
            details["destination_port"],
            details["source_port"],
            details["protocol"]
        )

        # Determine the packet direction
        if flow_key in self.flows:
            flow = self.flows[flow_key]
            direction = "forward"

        elif reverse_key in self.flows:
            flow = self.flows[reverse_key]
            direction = "backward"

        else:
            # Create a new flow
            flow = self.create_flow(details)
            self.flows[flow_key] = flow
            direction = "forward"

        # Update flow statistics
        self.update_flow(flow, details, direction)

        return flow

    def create_flow(self, details):

        return {
            "start_time": details["timestamp"],
            "last_time": details["timestamp"],

            "forward_lengths": [],
            "backward_lengths": [],

            "forward_times": [],
            "backward_times": [],

            "all_times": [],

            "flags": defaultdict(int),

            "total_packets": 0
        }

    def update_flow(self, flow, details, direction):

        timestamp = details["timestamp"]
        packet_length = details["packet_length"]

        if direction == "forward":
            flow["forward_lengths"].append(packet_length)
            flow["forward_times"].append(timestamp)

        else:
            flow["backward_lengths"].append(packet_length)
            flow["backward_times"].append(timestamp)

        flow["all_times"].append(timestamp)

        flow["last_time"] = timestamp

        flow["total_packets"] += 1

        # Count TCP flags
        flags = details["flags"]

        for flag_name, flag_value in [
            ("FIN", 0x01),
            ("SYN", 0x02),
            ("RST", 0x04),
            ("PSH", 0x08),
            ("ACK", 0x10),
            ("URG", 0x20)
        ]:

            if int(flags) & flag_value:
                flow["flags"][flag_name] += 1
    
    def calculate_features(self, flow):

        # Packet lengths
        fwd = flow["forward_lengths"]
        bwd = flow["backward_lengths"]

        # Packet timestamps
        all_times = flow["all_times"]
        fwd_times = flow["forward_times"]
        bwd_times = flow["backward_times"]

        # Calculate time differences between packets
        flow_iat = np.diff(all_times) * 1_000_000
        fwd_iat = np.diff(fwd_times) * 1_000_000
        bwd_iat = np.diff(bwd_times) * 1_000_000

        # Flow duration in microseconds
        duration = (flow["last_time"] - flow["start_time"]) * 1_000_000

        # Total packet counts
        total_fwd = len(fwd)
        total_bwd = len(bwd)
        total_packets = total_fwd + total_bwd

        # Total packet lengths
        total_fwd_bytes = sum(fwd)
        total_bwd_bytes = sum(bwd)
        total_bytes = total_fwd_bytes + total_bwd_bytes

        # Avoid division by zero
        duration_seconds = duration / 1_000_000

        if duration_seconds > 0:
            flow_bytes_s = total_bytes / duration_seconds
            flow_packets_s = total_packets / duration_seconds
        else:
            flow_bytes_s = 0
            flow_packets_s = 0

        # Helper function for packet length statistics
        def get_stats(values):
            if len(values) == 0:
                return 0, 0, 0, 0

            return (
                float(np.max(values)),
                float(np.min(values)),
                float(np.mean(values)),
                float(np.std(values))
            )

        fwd_max, fwd_min, fwd_mean, fwd_std = get_stats(fwd)
        bwd_max, bwd_min, bwd_mean, bwd_std = get_stats(bwd)

        # Helper function for inter-arrival time statistics
        def get_iat_stats(values):
            if len(values) == 0:
                return 0, 0, 0, 0

            return (
                float(np.mean(values)),
                float(np.std(values)),
                float(np.max(values)),
                float(np.min(values))
            )

        flow_iat_mean, flow_iat_std, flow_iat_max, flow_iat_min = get_iat_stats(flow_iat)
        fwd_iat_mean, fwd_iat_std, fwd_iat_max, fwd_iat_min = get_iat_stats(fwd_iat)
        bwd_iat_mean, bwd_iat_std, bwd_iat_max, bwd_iat_min = get_iat_stats(bwd_iat)

        features = {
            "flow_duration": duration,
            "total_fwd_packets": total_fwd,
            "total_backward_packets": total_bwd,
            "total_length_of_fwd_packets": total_fwd_bytes,
            "total_length_of_bwd_packets": total_bwd_bytes,

            "fwd_packet_length_max": fwd_max,
            "fwd_packet_length_min": fwd_min,
            "fwd_packet_length_mean": fwd_mean,
            "fwd_packet_length_std": fwd_std,

            "bwd_packet_length_max": bwd_max,
            "bwd_packet_length_min": bwd_min,
            "bwd_packet_length_mean": bwd_mean,
            "bwd_packet_length_std": bwd_std,

            "flow_bytes_s": flow_bytes_s,
            "flow_packets_s": flow_packets_s,

            "flow_iat_mean": flow_iat_mean,
            "flow_iat_std": flow_iat_std,
            "flow_iat_max": flow_iat_max,
            "flow_iat_min": flow_iat_min,

            "fwd_iat_total": float(np.sum(fwd_iat)),
            "fwd_iat_mean": fwd_iat_mean,
            "fwd_iat_std": fwd_iat_std,
            "fwd_iat_max": fwd_iat_max,
            "fwd_iat_min": fwd_iat_min,

            "bwd_iat_total": float(np.sum(bwd_iat)),
            "bwd_iat_mean": bwd_iat_mean,
            "bwd_iat_std": bwd_iat_std,
            "bwd_iat_max": bwd_iat_max,
            "bwd_iat_min": bwd_iat_min,

            "fin_flag_count": flow["flags"]["FIN"],
            "syn_flag_count": flow["flags"]["SYN"],
            "rst_flag_count": flow["flags"]["RST"],
            "psh_flag_count": flow["flags"]["PSH"],
            "ack_flag_count": flow["flags"]["ACK"],
            "urg_flag_count": flow["flags"]["URG"],

            "down_up_ratio": total_bwd / total_fwd if total_fwd else 0,

            "average_packet_size": total_bytes / total_packets if total_packets else 0,
            "avg_fwd_segment_size": total_fwd_bytes / total_fwd if total_fwd else 0,
            "avg_bwd_segment_size": total_bwd_bytes / total_bwd if total_bwd else 0
        }

        return features
    def get_expired_flows(self, current_time=None):
        if current_time is None:
            current_time = time.time()

        expired = []

        for flow_key, flow in list(self.flows.items()):

            idle_time = current_time - flow["last_time"]

            if idle_time >= Config.FLOW_IDLE_TIMEOUT:
                features = self.calculate_features(flow)

                expired.append({
                     "flow_key": flow_key,
                     "features": features
                })

                del self.flows[flow_key]

        return expired

