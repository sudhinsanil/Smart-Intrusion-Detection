
from threading import Event
from sids.database import initialize_database, save_detection
from scapy.all import sniff

from sids.flow_tracker import FlowTracker
from sids.detection import DetectionEngine


class LiveMonitor:

    def __init__(self):
        self.tracker = FlowTracker()
        self.engine = DetectionEngine()
        self.running = False
        self.stop_event = Event()

        initialize_database()

    def packet_callback(self, packet):
        self.tracker.process_packet(packet)

    def display_results(self, results):

        for result in results:

            print("\n========== FLOW ANALYSIS RESULT ==========")

            print("Flow:", result["flow_key"])
            print("Prediction:", result["prediction"])

            save_detection(result)

            print("\nConfidence:")

            for class_name, probability in result["confidence"].items():
                print(
                    class_name,
                    ":",
                    round(probability * 100, 2),
                    "%"
                )

            print("==========================================")

    def start(self):

        if self.running:
            return

        self.running = True
        self.stop_event.clear()

        print("Starting live network monitoring...")

        try:

            while not self.stop_event.is_set():

                sniff(
                    filter="tcp or udp",
                    prn=self.packet_callback,
                    timeout=1,
                    store=False
                )

                expired = self.tracker.get_expired_flows()

                results = self.engine.analyse_expired_flows(expired)

                self.display_results(results)

        finally:

            self.running = False

            remaining = []

            for flow_key, flow in list(self.tracker.flows.items()):

                remaining.append({
                    "flow_key": flow_key,
                    "features": self.tracker.calculate_features(flow)
                })

            results = self.engine.analyse_expired_flows(remaining)

            self.display_results(results)

            self.tracker.flows.clear()

            print("Monitoring stopped.")

    def stop(self):

        if self.running:
            self.stop_event.set()
            print("Stopping monitoring...")
