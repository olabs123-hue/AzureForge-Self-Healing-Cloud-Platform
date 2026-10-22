"""Send sample incident to Kafka for local end-to-end ingestion checks."""
import json
import os
import uuid
from kafka import KafkaProducer

producer = KafkaProducer(
    bootstrap_servers=os.getenv('KAFKA_BOOTSTRAP_SERVERS', 'localhost:9092'),
    value_serializer=lambda obj: json.dumps(obj).encode('utf-8'),
)
event = {'event_id': str(uuid.uuid4()), 'service': 'azurescale-api',
         'severity': 'warning', 'error_rate': 0.2}
producer.send('incidents', event).get(timeout=15)
producer.flush()
print(json.dumps(event))
