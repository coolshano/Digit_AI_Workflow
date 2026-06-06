from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import psycopg2

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class AnalyticsRequest(BaseModel):
    station: str
    people_count: int
    group_count: int
    baggage_count: int


DB_CONFIG = {
    "host": "digit-postgres",
    "port": 5432,
    "database": "digit",
    "user": "digit",
    "password": "digit123"
}


def get_connection():
    return psycopg2.connect(**DB_CONFIG)


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.post("/analytics")
def process(data: AnalyticsRequest):
    taxis_needed = data.group_count

    if data.people_count > 50:
        demand = "HIGH"
    elif data.people_count > 20:
        demand = "MEDIUM"
    else:
        demand = "LOW"

    conn = None
    cursor = None

    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute(
            """
            INSERT INTO queue_metrics
            (
                station,
                people_count,
                group_count,
                baggage_count,
                estimated_taxis,
                demand_level
            )
            VALUES (%s,%s,%s,%s,%s,%s)
            """,
            (
                data.station,
                data.people_count,
                data.group_count,
                data.baggage_count,
                taxis_needed,
                demand
            )
        )

        conn.commit()

        return {
            "status": "stored",
            "station": data.station,
            "people_count": data.people_count,
            "group_count": data.group_count,
            "estimated_taxis": taxis_needed,
            "demand_level": demand
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )

    finally:
        if cursor:
            cursor.close()

        if conn:
            conn.close()


@app.get("/latest")
def get_latest():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT
            station,
            people_count,
            group_count,
            baggage_count,
            estimated_taxis,
            demand_level,
            created_at
        FROM queue_metrics
        ORDER BY created_at DESC
        LIMIT 1
        """
    )

    row = cursor.fetchone()

    cursor.close()
    conn.close()

    if not row:
        return {"message": "No data available"}

    return {
        "station": row[0],
        "people_count": row[1],
        "group_count": row[2],
        "baggage_count": row[3],
        "estimated_taxis": row[4],
        "demand_level": row[5],
        "created_at": str(row[6])
    }


@app.get("/metrics")
def get_metrics():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT
            id,
            station,
            people_count,
            group_count,
            baggage_count,
            estimated_taxis,
            demand_level,
            created_at
        FROM queue_metrics
        ORDER BY created_at DESC
        LIMIT 100
        """
    )

    rows = cursor.fetchall()

    cursor.close()
    conn.close()

    return [
        {
            "id": row[0],
            "station": row[1],
            "people_count": row[2],
            "group_count": row[3],
            "baggage_count": row[4],
            "estimated_taxis": row[5],
            "demand_level": row[6],
            "created_at": str(row[7])
        }
        for row in rows
    ]


@app.get("/stations")
def get_stations():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT
            station,
            COUNT(*) as total_events,
            MAX(created_at)
        FROM queue_metrics
        GROUP BY station
        ORDER BY station
        """
    )

    rows = cursor.fetchall()

    cursor.close()
    conn.close()

    return [
        {
            "station": row[0],
            "total_events": row[1],
            "last_seen": str(row[2])
        }
        for row in rows
    ]


@app.get("/predictions")
def get_predictions():
    latest = get_latest()

    if "people_count" not in latest:
        return {"message": "No data available"}

    predicted_people = int(latest["people_count"] * 1.2)

    return {
        "station": latest["station"],
        "current_people": latest["people_count"],
        "predicted_people_next_hour": predicted_people,
        "recommended_taxis_next_hour": max(
            1,
            round(predicted_people / 4)
        ),
        "confidence": "demo"
    }