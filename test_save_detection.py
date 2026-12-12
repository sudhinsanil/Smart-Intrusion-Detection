from config import Config
from sids.database import initialize_database, save_detection, get_detections
initialize_database()

test_result = {
    "flow_key": (
        "192.168.1.5",
        "93.184.216.34",
        51000,
        443,
        "TCP"
    ),
    "prediction": "BENIGN",
    "confidence": {
        "BENIGN": 0.9688,
        "PortScan": 0.0312
    },
    "features": {}
}

save_detection(test_result)

print("Test detection saved successfully!")
print("\nDatabase location:", Config.DATABASE)

records = get_detections()
print("Records immediately after saving:", len(records))