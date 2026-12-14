# IoT MQTT → Confluent Cloud → Flink

🇧🇷 [Leia em português](README.pt-BR.md)

End-to-end hybrid IoT demo: simulated sensors publish telemetry over MQTT, the data flows through a local Confluent Platform, is mirrored to Confluent Cloud with Cluster Linking, and is turned into a "last known value" table with Flink SQL.

```
sensors (iot_producer.py)
   │ MQTT
   ▼
Mosquitto ──MQTT Source Connector──┐
   │                               ▼
   └─(bridge)─► IBM MQ ──IBM MQ Source──► Confluent Platform (Kafka)
                                           │  Cluster Linking (source-initiated, outbound)
                                           ▼
                                  Confluent Cloud (mirror topics)
                                           │  Flink SQL
                                           ▼
                          iot_telemetry_parsed ► iot_last_value (upsert)
```

## Repository layout

| Path | Purpose |
|---|---|
| `producer/iot_producer.py` | Sensor simulator (JSON over MQTT, topic `iot/sensors/<id>/telemetry`) |
| `producer/mqtt_to_ibmmq_bridge.py` | Forwards MQTT messages to an IBM MQ queue |
| `docker-compose.yml`, `mosquitto/` | Mosquitto and IBM MQ containers (joins an existing `cp-all-in-one` network) |
| `mqtt-source-connector.json`, `ibmmq-source-connector.json` | Kafka Connect source connectors |
| `cloud-link/` | Cluster Linking configs and steps (on-prem → Confluent Cloud) |
| `flink/cloud-last-value.sql` | Flink SQL: parsing layer and last-value cache |
| `runbook/` | Step-by-step demo runbook (`index-en.html` in English, `index.html` in Portuguese) |

## Prerequisites

- Docker and an existing Confluent Platform (`cp-all-in-one`) running locally
- A Confluent Cloud Dedicated cluster with a Flink compute pool
- Python 3.9+ (`pip install -r producer/requirements.txt`)

## Quick start

1. Start the brokers: `docker compose up -d`
2. Create the connectors: `curl -X POST -H 'Content-Type: application/json' --data @mqtt-source-connector.json http://localhost:8083/connectors` (same for the IBM MQ one)
3. Run the simulator: `python producer/iot_producer.py --devices 8 --interval 1`
4. Set up Cluster Linking: see [cloud-link/README.en.md](cloud-link/README.en.md)
5. Run the statements in `flink/cloud-last-value.sql` one at a time, in order
6. Follow the full demo script in `runbook/index-en.html` (open it in a browser)

## Credentials

`cloud-link/source-link.config` holds real Confluent Cloud credentials and is **git-ignored**. Copy `cloud-link/source-link.config.example` to that name and fill in your API key/secret. IDs such as `lkc-XXXXXX` and `env-XXXXXX` are placeholders. The `passw0rd` values are the default IBM MQ developer-image passwords, for local demo use only.

## Status

The Flink statements (`$rowtime`, `changelog.mode = upsert`, CTAS) are not yet fully validated; rehearse before presenting. Mosquitto runs anonymous and without TLS: this is a demo, not a hardened setup.
