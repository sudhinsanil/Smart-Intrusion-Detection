from config import Config
from sids.database import get_detections

print("Database location:")
print(Config.DATABASE)

detections = get_detections()

print("\nTotal records:", len(detections))

for item in detections:
    print(item["id"], item["prediction"], item["source_ip"])