import sqlite3
import json

from config import Config


def initialize_database():

    # Create the database folder if it doesn't exist
    Config.DATABASE.parent.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(Config.DATABASE)

    connection.execute("""
        CREATE TABLE IF NOT EXISTS detections (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            detected_at TEXT DEFAULT CURRENT_TIMESTAMP,

            source_ip TEXT,
            destination_ip TEXT,

            source_port INTEGER,
            destination_port INTEGER,

            protocol TEXT,

            prediction TEXT,

            confidence TEXT,

            features TEXT
        )
    """)

    connection.commit()
    connection.close()


def save_detection(result):
    flow_key = result["flow_key"]

    connection = sqlite3.connect(Config.DATABASE)

    try:
        cursor = connection.execute("""
            INSERT INTO detections (
                source_ip,
                destination_ip,
                source_port,
                destination_port,
                protocol,
                prediction,
                confidence,
                features
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            flow_key[0],
            flow_key[1],
            flow_key[2],
            flow_key[3],
            flow_key[4],
            result["prediction"],
            json.dumps(result["confidence"]),
            json.dumps(result["features"])
        ))

        connection.commit()

        print("Inserted record ID:", cursor.lastrowid)
        print("Database used:", Config.DATABASE)

    except Exception as error:
        connection.rollback()
        print("DATABASE ERROR:", error)

    finally:
        connection.close()
    
def get_detections(limit=100):

    connection = sqlite3.connect(Config.DATABASE)

    connection.row_factory = sqlite3.Row

    rows = connection.execute("""
        SELECT *
        FROM detections
        ORDER BY id DESC
        LIMIT ?
    """, (limit,)).fetchall()

    connection.close()

    detections = []

    for row in rows:

        detection = dict(row)

        detection["confidence"] = json.loads(
            detection["confidence"]
        )

        detection["features"] = json.loads(
            detection["features"]
        )

        detections.append(detection)

    return detections
def get_dashboard_stats():
    connection = sqlite3.connect(Config.DATABASE)

    total = connection.execute(
        "SELECT COUNT(*) FROM detections"
    ).fetchone()[0]

    benign = connection.execute(
        "SELECT COUNT(*) FROM detections WHERE prediction = 'BENIGN'"
    ).fetchone()[0]

    portscan = connection.execute(
        "SELECT COUNT(*) FROM detections WHERE prediction = 'PortScan'"
    ).fetchone()[0]

    connection.close()

    return {
        "total": total,
        "benign": benign,
        "portscan": portscan
    }
    

def get_detections_by_date(start_date, end_date):

    connection = sqlite3.connect(Config.DATABASE)
    connection.row_factory = sqlite3.Row

    rows = connection.execute("""
        SELECT *
        FROM detections
        WHERE date(detected_at) BETWEEN ? AND ?
        ORDER BY id DESC
    """, (start_date, end_date)).fetchall()

    connection.close()

    detections = []

    for row in rows:

        detection = dict(row)

        detection["confidence"] = json.loads(
            detection["confidence"]
        )

        detection["features"] = json.loads(
            detection["features"]
        )

        detections.append(detection)

    return detections
 
def get_detection_by_id(detection_id):

    connection = sqlite3.connect(Config.DATABASE)
    connection.row_factory = sqlite3.Row

    row = connection.execute("""
        SELECT *
        FROM detections
        WHERE id = ?
    """, (detection_id,)).fetchone()

    connection.close()

    if row is None:
        return None

    detection = dict(row)

    detection["confidence"] = json.loads(detection["confidence"])
    detection["features"] = json.loads(detection["features"])

    return detection

    connection.commit()
    connection.close() 