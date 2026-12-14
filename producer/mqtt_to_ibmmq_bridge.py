#!/usr/bin/env python3
"""Ponte MQTT -> IBM MQ (REST messaging API).

Assina iot/sensors/+/telemetry no Mosquitto e grava cada mensagem na fila do IBM MQ.
Necessária porque o container IBM MQ Developer não inclui o MQ Telemetry (MQXR).
"""
import argparse
import base64
import ssl
import urllib.request

import paho.mqtt.client as mqtt

p = argparse.ArgumentParser()
p.add_argument("--mqtt-host", default="localhost")
p.add_argument("--mqtt-port", type=int, default=1883)
p.add_argument("--topic", default="iot/sensors/+/telemetry")
p.add_argument("--mq-url", default="https://localhost:9443/ibmmq/rest/v2/messaging/qmgr/QM1/queue/DEV.QUEUE.1/message")
p.add_argument("--user", default="app")
p.add_argument("--password", default="passw0rd")
a = p.parse_args()

# certificado autoassinado do MQ Developer: apenas para ambiente local
ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE
auth = "Basic " + base64.b64encode(f"{a.user}:{a.password}".encode()).decode()


def on_connect(client, userdata, flags, rc, props=None):
    client.subscribe(a.topic, qos=1)
    print(f"Ponte ativa: {a.topic} -> {a.mq_url}")


def on_message(client, userdata, msg):
    req = urllib.request.Request(
        a.mq_url, data=msg.payload, method="POST",
        headers={"Authorization": auth, "ibm-mq-rest-csrf-token": "x",
                 "Content-Type": "text/plain;charset=utf-8"})
    try:
        urllib.request.urlopen(req, context=ctx, timeout=10).close()
    except Exception as e:
        print(f"ERRO ao gravar no MQ: {e}")


c = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id="mqtt-ibmmq-bridge")
c.on_connect = on_connect
c.on_message = on_message
c.connect(a.mqtt_host, a.mqtt_port, 60)
c.loop_forever()
