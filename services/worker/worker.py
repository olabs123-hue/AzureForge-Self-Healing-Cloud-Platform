"""Idempotent Kafka incident ingester: commits offsets only after database success."""
import json
import logging
import os
import time
import psycopg
from kafka import KafkaConsumer

logging.basicConfig(level=logging.INFO)
LOG = logging.getLogger(__name__)
DDL = """CREATE TABLE IF NOT EXISTS incidents (
    event_id TEXT PRIMARY KEY,
    service TEXT NOT NULL,
    severity TEXT NOT NULL,
    detail JSONB NOT NULL,
    received_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
)"""

def main():
    dsn = os.environ["DATABASE_URL"]
    broker = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "kafka:9092")
    while True:
        try:
            with psycopg.connect(dsn) as conn:
                conn.execute(DDL)
            break
        except psycopg.OperationalError:
            LOG.warning("Database unavailable; retrying")
            time.sleep(3)
    while True:
        try:
            consumer = KafkaConsumer(
                "incidents", bootstrap_servers=broker, group_id="azurescale-workers",
                enable_auto_commit=False, auto_offset_reset="earliest",
                value_deserializer=lambda b: json.loads(b.decode("utf-8")),
            )
            for msg in consumer:
                item = msg.value
                with psycopg.connect(dsn) as conn:
                    conn.execute(
                        "INSERT INTO incidents(event_id, service, severity, detail) "
                        "VALUES (%s, %s, %s, %s::jsonb) ON CONFLICT(event_id) DO NOTHING",
                        (item["event_id"], item["service"], item["severity"], json.dumps(item)),
                    )
                consumer.commit()
                LOG.info("Persisted event %s", item["event_id"])
        except Exception:
            LOG.exception("Consumer error; reconnecting")
            time.sleep(3)

if __name__ == "__main__":
    main()
