#!/usr/bin/env python3
"""Simulador de sensores IoT: publica telemetria JSON em um broker MQTT.

Tópico: iot/sensors/<device_id>/telemetry
"""
import argparse
import json
import random
import signal
import time
from datetime import datetime, timezone

import paho.mqtt.client as mqtt


class Sensor:
    def __init__(self, device_id: str):
        self.device_id = device_id
        self.temp = random.uniform(18, 30)
        self.hum = random.uniform(40, 70)
        self.battery = random.uniform(70, 100)

    def read(self) -> dict:
        # random walk para valores realistas
        self.temp += random.uniform(-0.4, 0.4)
        self.hum = min(100, max(0, self.hum + random.uniform(-1, 1)))
        self.battery = max(0, self.battery - random.uniform(0, 0.02))
        return {
            "device_id": self.device_id,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "temperature_c": round(self.temp, 2),
            "humidity_pct": round(self.hum, 2),
            "battery_pct": round(self.battery, 2),
            "status": "ALERT" if self.temp > 32 else "OK",
        }


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--host", default="localhost")
    p.add_argument("--port", type=int, default=1883)
    p.add_argument("--devices", type=int, default=5)
    p.add_argument("--interval", type=float, default=1.0, help="segundos entre leituras")
    p.add_argument("--qos", type=int, default=1, choices=[0, 1, 2])
    a = p.parse_args()

    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id="iot-simulator")
    client.connect(a.host, a.port, keepalive=60)
    client.loop_start()

    sensors = [Sensor(f"sensor-{i:03d}") for i in range(1, a.devices + 1)]
    running = True

    def stop(*_):
        nonlocal running
        running = False

    signal.signal(signal.SIGINT, stop)
    signal.signal(signal.SIGTERM, stop)

    print(f"Publicando {a.devices} sensores em {a.host}:{a.port} (Ctrl+C para parar)")
    while running:
        for s in sensors:
            topic = f"iot/sensors/{s.device_id}/telemetry"
            payload = json.dumps(s.read())
            client.publish(topic, payload, qos=a.qos)
            print(f"{topic} -> {payload}")
        time.sleep(a.interval)

    client.loop_stop()
    client.disconnect()


if __name__ == "__main__":
    main()
