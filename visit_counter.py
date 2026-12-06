import json
import math
from datetime import datetime

GPS_FILE = "locations.jsonl"
VISIT_RADIUS = 50
MIN_VISIT_SECONDS = 5 * 60
MAX_GAP_SECONDS = 120


def distance_metres(lat1, lon1, lat2, lon2):
    earth_radius = 6371000

    lat1 = math.radians(lat1)
    lat2 = math.radians(lat2)
    difference_lat = math.radians(lat2 - lat1)
    difference_lon = math.radians(lon2 - lon1)

    a = (
        math.sin(difference_lat / 2) ** 2
        + math.cos(lat1)
        * math.cos(lat2)
        * math.sin(difference_lon / 2) ** 2
    )

    return earth_radius * 2 * math.atan2(
        math.sqrt(a), math.sqrt(1 - a)
    )


def finish_visit(points, visits):
    if len(points) < 2:
        return

    duration = (
        points[-1]["time"] - points[0]["time"]
    ).total_seconds()

    if duration >= MIN_VISIT_SECONDS:
        visits.append({
            "latitude": points[0]["latitude"],
            "longitude": points[0]["longitude"],
            "minutes": round(duration / 60, 1)
        })


def count_visits():
    visits = []
    current_visit = []

    try:
        with open(GPS_FILE, "r") as file:
            for line in file:
                try:
                    record = json.loads(line)
                    record["time"] = datetime.fromisoformat(
                        record["received_at"]
                    )
                except (json.JSONDecodeError, KeyError, ValueError):
                    continue

                if not current_visit:
                    current_visit.append(record)
                    continue

                previous = current_visit[-1]

                gap = (
                    record["time"] - previous["time"]
                ).total_seconds()

                distance = distance_metres(
                    current_visit[0]["latitude"],
                    current_visit[0]["longitude"],
                    record["latitude"],
                    record["longitude"]
                )

                if gap > MAX_GAP_SECONDS or distance > VISIT_RADIUS:
                    finish_visit(current_visit, visits)
                    current_visit = [record]
                else:
                    current_visit.append(record)

        finish_visit(current_visit, visits)

        print("Confirmed visits:", len(visits))

        for number, visit in enumerate(visits, start=1):
            print(
                f"Visit {number}: "
                f"{visit['latitude']}, {visit['longitude']} "
                f"for {visit['minutes']} minutes"
            )

    except FileNotFoundError:
        print("GPS data file not found.")


if __name__ == "__main__":
    count_visits()