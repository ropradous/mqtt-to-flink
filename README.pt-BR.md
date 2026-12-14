# IoT MQTT → Confluent Cloud → Flink

🇺🇸 [Read in English](README.md)

Demo híbrida de IoT ponta a ponta: sensores simulados publicam telemetria via MQTT, os dados passam por um Confluent Platform local, são espelhados para o Confluent Cloud com Cluster Linking e viram uma tabela de "último valor conhecido" com Flink SQL.

```
sensores (iot_producer.py)
   │ MQTT
   ▼
Mosquitto ──MQTT Source Connector──┐
   │                               ▼
   └─(bridge)─► IBM MQ ──IBM MQ Source──► Confluent Platform (Kafka)
                                           │  Cluster Linking (iniciado na origem, outbound)
                                           ▼
                                  Confluent Cloud (mirror topics)
                                           │  Flink SQL
                                           ▼
                          iot_telemetry_parsed ► iot_last_value (upsert)
```

## Estrutura do repositório

| Caminho | Função |
|---|---|
| `producer/iot_producer.py` | Simulador de sensores (JSON via MQTT, tópico `iot/sensors/<id>/telemetry`) |
| `producer/mqtt_to_ibmmq_bridge.py` | Encaminha mensagens MQTT para uma fila IBM MQ |
| `docker-compose.yml`, `mosquitto/` | Containers do Mosquitto e IBM MQ (usa a rede de um `cp-all-in-one` existente) |
| `mqtt-source-connector.json`, `ibmmq-source-connector.json` | Source connectors do Kafka Connect |
| `cloud-link/` | Configs e passos do Cluster Linking (on-prem → Confluent Cloud) |
| `flink/cloud-last-value.sql` | Flink SQL: camada tratada e cache de último valor |
| `runbook/` | Roteiro passo a passo da demo (`index.html` em português, `index-en.html` em inglês) |

## Pré-requisitos

- Docker e um Confluent Platform (`cp-all-in-one`) já rodando localmente
- Cluster Confluent Cloud Dedicated com um compute pool do Flink
- Python 3.9+ (`pip install -r producer/requirements.txt`)

## Início rápido

1. Suba os brokers: `docker compose up -d`
2. Crie os conectores: `curl -X POST -H 'Content-Type: application/json' --data @mqtt-source-connector.json http://localhost:8083/connectors` (idem para o IBM MQ)
3. Rode o simulador: `python producer/iot_producer.py --devices 8 --interval 1`
4. Configure o Cluster Linking: veja [cloud-link/README.md](cloud-link/README.md)
5. Rode os comandos de `flink/cloud-last-value.sql` um por vez, na ordem
6. Siga o roteiro completo em `runbook/index.html` (abra no navegador)

## Credenciais

`cloud-link/source-link.config` contém credenciais reais do Confluent Cloud e está no **.gitignore**. Copie `cloud-link/source-link.config.example` para esse nome e preencha sua API key/secret. IDs como `lkc-XXXXXX` e `env-XXXXXX` são placeholders. Os `passw0rd` são as senhas padrão da imagem de desenvolvimento do IBM MQ, só para uso local na demo.

## Status

Os comandos Flink (`$rowtime`, `changelog.mode = upsert`, CTAS) ainda não foram totalmente validados; ensaie antes de apresentar. O Mosquitto roda anônimo e sem TLS: é uma demo, não uma configuração endurecida.
