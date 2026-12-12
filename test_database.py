from sids.database import initialize_database, get_detections

initialize_database()

detections = get_detections()

print("Total detections:", len(detections))

for detection in detections:

    print("\n---------- SAVED DETECTION ----------")

    print("ID:", detection["id"])
    print("Date:", detection["detected_at"])

    print("Source IP:", detection["source_ip"])
    print("Destination IP:", detection["destination_ip"])

    print("Protocol:", detection["protocol"])

    print("Prediction:", detection["prediction"])

    print("Confidence:", detection["confidence"])

    print("Number of features:", len(detection["features"]))