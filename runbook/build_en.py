import html, collections, base64, os
E = html.escape
HERE = os.path.dirname(os.path.abspath(__file__))

R = [
(1,"Distributed architecture by zones (OT, ZONA DMZ, ZONA DE CLOUD/DC, cloud)","P","1","Logical zones on a single Docker network; the cloud is real (Confluent Cloud, Azure)."),
(2,"Read-only mode for critical control systems","P","1","The flow is read/publish only; there is no write path. No access control enforces this on the simulated ZONA IOT Local."),
(3,"OT command/write optional, segregated, disabled by default and approved","N","1","Not implemented. Talk track: no write connector to OT was created."),
(4,"No direct access from corporate consumers to OT","P","1, 2","Consumers read from Kafka, IBM MQ and Cloud, never from the simulator/Mosquitto. No real firewall between zones."),
(5,"Hybrid deployment (appliance/VM in ZONA IOT Local, containers/OpenShift in ZONA DMZ/IT)","P","1, 7","Hybrid on-prem (Docker) + cloud demonstrated. OpenShift is not."),
(6,"Incremental expansion by plant, area, line or use case","P","2","Sensors (--devices) and connectors can be added without redesign. Distinct plants are not demonstrated."),
(7,"Real-time, near-real-time, batch, event and log ingestion, with per-source policy","P","2","Real-time/events only. Batch, logs and per-source frequency policies are not."),
(8,"Last known value through a controlled cache","P","8","iot_last_value table in Flink on Cloud. Rehearse first: the SQL is not yet validated."),
(9,"Rate limiting, backpressure, priorities, batching, buffering, store-and-forward","P","3","Buffering and store-and-forward demonstrated (IBM MQ queue). Rate limiting, backpressure and priorities are not."),
(10,"MQTT / MQTT Sparkplug B","P","2","MQTT yes (Mosquitto + MQTT Source). Payload is JSON, not Sparkplug B."),
(11,"Compensating controls for protocols without encryption/authentication","N","","Not covered. Mosquitto is anonymous and without TLS."),
(12,"REST, AMQP, Kafka protocol, WebSockets, database connectors","P","2, 6, 7","Kafka, MQTT, JMS/IBM MQ and REST (Connect and Cloud) demonstrated. AMQP, WebSocket and databases are not."),
(13,"Apache Kafka integration (publish and consume)","D","2","Local Confluent Platform and Confluent Cloud."),
(14,"Stream data processing","P","8","Flink SQL on Cloud. Rehearse first: not yet validated."),
(15,"Reduce point-to-point integrations (publish/subscribe)","D","2","One published data point, several consumers and paths."),
(16,"Producers publish without knowing consumers","D","2","The simulator only knows the MQTT topic."),
(17,"Multiple consumers of the same data without overloading the source","D","2","Two consumer groups reading iot-telemetry; the source publishes once."),
(18,"Request/reply and synchronous queries through intermediary services","N","","Not covered."),
(19,"Retention, replay, last value, queues, persistent topics, unavailable consumers","D","3, 4, 8","Retention, replay, queue and stopped consumer demonstrated. Last value via Flink (see item 8)."),
(20,"Kafka or equivalent for publish, consume, streaming, retention and reprocessing","D","2, 4","Kafka as the event backbone."),
(21,"Event-based communication","D","2","Telemetry published as events."),
(22,"Event-driven architecture (EDA)","D","2, 3","The whole flow is event-driven."),
(23,"On-demand query (pull) and event receipt (push), mediated in ZONA DMZ/IT","P","8","Push demonstrated. On-demand pull only as a SELECT on the last-value table."),
(24,"Separate raw, treated, contextualized, aggregated, calculated and published data","P","8","Raw (iot-telemetry), treated (iot_telemetry_parsed) and last value. No contextualized or aggregated layers."),
(25,"Preserve original payload and record transformations","P","2, 8","Original payload preserved in the raw topic. The SMT transformation is declared in the connector JSON; there is no audit record."),
(26,"Standardize names, units, structures, hierarchies, types and metadata","P","8","Flink standardizes fields and types. No unit or hierarchy standardization."),
(27,"Schema Registry (versioning, validation, compatibility)","P","","Component present in the environment, but no schemas registered and no validation."),
(28,"Out-of-standard message rejected, flagged or sent to quarantine/DLQ","N","","Not implemented. A Flink SQL draft is still to be written."),
(29,"Quality indicators; delay, duplication, loss, reordering, gaps","P","5","Shows the delay between measurement and receipt. No quality indicators or duplicate detection."),
(30,"Domain with owner, custodian, classification, policy, consumers and SLA","N","","Not covered."),
(31,"Access approval workflow before provisioning","N","","Not covered."),
(32,"Data lineage from source to consumption","N","","Not verified. Stream Lineage on Cloud depends on Stream Governance being enabled."),
(33,"Audit trail of models, permissions, connectors, topics and schemas","N","","Not covered. Cloud audit logs exist but were not configured or shown."),
(34,"Network segmentation OT/ZONA DMZ/IT; zones and conduits","P","1","Logical segmentation only (Docker)."),
(35,"Block unauthorized traffic by default","N","","Not covered."),
(36,"Strong authentication for users, applications, devices and brokers","P","7","Only on the link to Cloud (API key over TLS). MQTT anonymous, local Kafka without authentication."),
(37,"Integration with AD, Entra ID, LDAP, SAML or OIDC","N","","Not covered."),
(38,"Certificates, TLS/mTLS, key management and secret rotation","P","7","TLS on the link to Cloud. No mTLS and no automatic rotation."),
(39,"Granular RBAC/ABAC by topic, asset, domain and classification","N","","Not covered in the local environment."),
(40,"Encryption at rest and a vault for secrets","N","","Not covered. Secrets are in local files."),
(41,"Access and change logs sent to SIEM/SOC","N","","Not covered."),
(42,"Dedicated ZONA DMZ components (control, inspection, filtering, cache, buffering)","P","1, 3","IBM MQ plays the intermediary and buffer role. No inspection or filtering."),
(43,"Flow OT → ZONA DMZ → IT; reverse only if approved","D","1, 7","Source-initiated link (OUTBOUND): Cloud does not initiate connections to the local network."),
(44,"Dedicated brokers/gateways per zone, with independent policies","P","1","Mosquitto (OT), IBM MQ (ZONA DMZ), Kafka (IT). Independent policies not configured."),
(45,"ZONA DMZ with cache, buffering and store-and-forward","D","3","The IBM MQ queue accumulates messages while the consumer is stopped."),
(46,"High throughput (tags, events, topics, connections)","N","","No load test. The environment is for demonstration."),
(47,"Low latency, priority and workload isolation","N","","Not covered."),
(48,"Horizontal scalability, clustering, load balancing, no single point of failure","N","","Single broker. Answer in conversation/architecture."),
(49,"High availability and automatic failover","N","","Cannot be demonstrated with 1 broker."),
(50,"Preserve messages during outages; autonomous local operation","P","3","Preservation demonstrated on the queue. Autonomous operation without Cloud was not tested."),
(51,"Backup, restore and DR with RPO/RTO","N","","Not covered. Warning: local broker data does not survive container recreation."),
(52,"Retention configurable per topic and data type","D","4","retention.ms changed per topic."),
(53,"Replay and reprocessing without overloading the source","D","4","A new consumer group reads the retained history."),
(54,"Reprocessing mechanisms on failure","P","3, 4","Offset reset and re-read. No DLQ."),
(55,"Monitor connectors, queues, brokers, consumers, throughput and latency","P","6","Control Center. No per-node CPU/memory/disk."),
(56,"Proactive alerts","N","","No alert rules configured."),
(57,"End-to-end message tracing","P","5, 6","We follow the same reading (device_id, measured_at) across all paths. No trace ID."),
(58,"Dev/Staging/Production, testing, rollback and maintenance without downtime","N","","Not covered."),
(59,"Detailed execution logs of integrations","P","6","Connector and container logs. No centralized collection."),
(60,"Modular, decoupled and declarative","D","2, 6","Connectors as JSON and infrastructure in compose."),
(61,"Versioning of configs, connectors and transformations; GitOps","P","6","Versionable files, but the folder is not yet in a git repository."),
(62,"Administrative APIs and documentation","D","6, 7","Connect REST and Cloud REST (link and mirror)."),
(63,"Minimize proprietary customization; make commercial dependencies explicit","P","1","MQTT and IBM MQ connectors are commercial (30-day trial). The MQTT → IBM MQ bridge is a custom script."),
(64,"APIs/data products governed by a catalog","N","","Not covered."),
(65,"Publishing to public, private or hybrid cloud","D","7","On-prem → Confluent Cloud (Azure East US)."),
(66,"APIM, ADF or equivalents as complementary layers","N","","Not covered."),
(67,"OpenShift compatible","N","","Cannot be demonstrated. Answer in conversation (Confluent for Kubernetes)."),
(68,"Default scope: secure read and publish","D","1","No writes to ZONA IOT Local."),
(69,"Heavy data outside the main bus","N","","Not covered."),
(70,"Transformation, enrichment and validation during streaming","P","8","Flink (parsing and last value). No enrichment or validation."),
(71,"Asynchronous or synchronous geo-replication between regions","D","7","Asynchronous Cluster Linking, on-prem → Azure East US."),
(72,"Delivery guarantee classes (high frequency, state, event)","N","","Not covered."),
(73,"Lifecycle of versioned contracts and schemas","N","","Not covered."),
(74,"Information observability (silence, delay, drift, synthetic test)","N","","Not covered. Silence detection is the next candidate."),
(75,"Temporal integrity (measurement ≠ publish ≠ receipt time)","D","5","timestamp field in the JSON (source) versus Kafka CreateTime (receipt). Producer clock synchronization is not covered."),
]
CNT = collections.Counter(r[2] for r in R)
LAB = {"D":"Demonstrated","P":"Partial","N":"Not covered"}

ACTS = [
("a1","Act 1","Context: architecture and zones",5,"Present the design and show that the Cloud cannot reach the local network.",
 [("Show the diagram in the Architecture section and name the four zones.",None,None),
  ("Show that the link is initiated from the local side (no inbound connection).",
   "grep -E 'link.mode|connection.mode|bootstrap' ~/iot-mqtt-confluent/cloud-link/source-link.config\ndocker exec broker kafka-cluster-links --bootstrap-server broker:29092 --list",
   "link.mode=SOURCE and connection.mode=OUTBOUND. The onprem-to-cloud link appears with state ACTIVE."),
  ("State what the environment does not do: no writes to ZONA IOT Local, zones are only logical, single broker.",None,None)],
 "The simulator only publishes. Nothing writes back to ZONA IOT Local. The local cluster is the one that opens the connection to the cloud."),
("a2","Act 2","MQTT ingestion and publish/subscribe",8,"Show both paths and the fan-out to several consumers.",
 [("Start the sensors in a terminal.",
   "cd ~/iot-mqtt-confluent && .venv/bin/python producer/iot_producer.py --devices 5 --interval 1",
   "One JSON line per sensor per second, on the topic iot/sensors/<id>/telemetry."),
  ("Path A (direct MQTT): in Control Center, open the iot-telemetry topic, Messages tab.",None,"New messages every second, with the same JSON as the terminal."),
  ("Path B (MQTT → IBM MQ → Kafka): open the iot-telemetry-2 topic.",None,"The same data arrives through another path."),
  ("Fan-out: open two terminals, each with a different consumer group, reading the same topic.",
   "docker exec broker kafka-console-consumer --bootstrap-server broker:29092 --topic iot-telemetry --group analytics\ndocker exec broker kafka-console-consumer --bootstrap-server broker:29092 --topic iot-telemetry --group historian",
   "Both receive everything. The simulator keeps publishing only once."),
  ("To prove incremental expansion, optionally restart the simulator with more sensors.",
   "pkill -f iot_producer.py; cd ~/iot-mqtt-confluent && .venv/bin/python producer/iot_producer.py --devices 8 --interval 1",
   "sensor-006 to sensor-008 appear without changing any connector.")],
 "The producer knows no one. Each consumer subscribes to what it needs."),
("a3","Act 3","Buffering and store-and-forward",7,"Show that the queue retains messages while the consumer is stopped.",
 [("Pause the connector that reads from IBM MQ.","curl -X PUT localhost:8083/connectors/ibmmq-iot-source/pause","Empty response (HTTP 202)."),
  ("Check the queue depth a few times.",
   "docker exec ibmmq bash -c 'echo \"DISPLAY QLOCAL(DEV.QUEUE.1) CURDEPTH\" | runmqsc QM1'",
   "CURDEPTH grows on each check. No message is lost."),
  ("In the IBM MQ console (https://localhost:9443/ibmmq/console), open the DEV.QUEUE.1 queue and show the retained messages.",None,"The JSON readings appear in the queue."),
  ("Resume the connector.","curl -X PUT localhost:8083/connectors/ibmmq-iot-source/resume","The iot-telemetry-2 topic receives the accumulated burst and the queue returns to zero.")],
 "The queue is the ZONA DMZ buffer. The consumer comes back and nothing was lost."),
("a4","Act 4","Retention and replay",5,"Show per-topic retention and reprocessing without touching the source.",
 [("Set the topic retention to 7 days.",
   "docker exec broker kafka-configs --bootstrap-server broker:29092 --entity-type topics --entity-name iot-telemetry --alter --add-config retention.ms=604800000",
   "Completed updating config for topic iot-telemetry."),
  ("Re-read the history with a new consumer group.",
   "docker exec broker kafka-console-consumer --bootstrap-server broker:29092 --topic iot-telemetry --from-beginning --group reprocessing --max-messages 5",
   "The first 5 retained messages, without querying the simulator."),
  ("Optional: rewind a consumer group to a point in time.",
   "docker exec broker kafka-consumer-groups --bootstrap-server broker:29092 --group analytics --topic iot-telemetry --reset-offsets --to-datetime 2026-12-09T00:00:00.000 --dry-run",
   "Shows the offsets that would be applied. Replace the date with one from today. Remove --dry-run and add --execute to apply (the group must be stopped).")],
 "Retention is a topic policy. Replay reads from the bus, not from the source."),
("a5","Act 5","Temporal integrity",3,"Separate the measurement time from the receipt time.",
 [("Read messages with the Kafka timestamp.",
   "docker exec broker kafka-console-consumer --bootstrap-server broker:29092 --topic iot-telemetry --property print.timestamp=true --max-messages 3",
   "CreateTime:… before the JSON. Compare it with the timestamp field inside the JSON.")],
 "The JSON timestamp field is the measurement at the source. CreateTime is the receipt in Kafka. They are distinct values."),
("a6","Act 6","Observability and administration",4,"Show health, lag and the administrative API.",
 [("In Control Center, open Connect and show both connectors RUNNING; then Topics, to see throughput.",None,"mqtt-iot-source and ibmmq-iot-source RUNNING."),
  ("Show the consumer group lag.",
   "docker exec broker kafka-consumer-groups --bootstrap-server broker:29092 --describe --group analytics",
   "LAG columns per partition."),
  ("Show that the configuration is declarative and managed through an API.",
   "cat ~/iot-mqtt-confluent/mqtt-source-connector.json\ncurl -s localhost:8083/connectors/mqtt-iot-source/status",
   "One JSON describes the connector. The same API creates, pauses and queries it.")],
 "Everything we configured is in files and is created through an API call."),
("a7","Act 7","Cloud: Cluster Linking and mirror",7,"Show replication to Confluent Cloud and create a mirror live.",
 [("In the Cloud console (environment env-XXXXXX, cluster lkc-XXXXXX), open Topics and the iot-telemetry topic.",None,"Topic marked as a mirror, receiving messages live."),
  ("Open Cluster Linking and the onprem-to-cloud link.",None,"State Active, with the mirror topics listed."),
  ("Create the iot-telemetry-2 mirror live (Cluster Linking → onprem-to-cloud → Mirror topics → add).",None,"iot-telemetry-2 appears as a mirror and starts receiving data."),
  ("Show the new mirror's messages in the Messages tab.",None,"Same JSON as path B, now in the Cloud.")],
 "Replication is asynchronous, from a source region to Azure East US, and initiated from the local side."),
("a8","Act 8","Streaming in the Cloud with Flink",8,"Show the per-sensor last-value cache, computed in the Cloud.",
 [("Open Flink → compute pool lfcp-XXXXXX → SQL workspace. Choose the catalog (environment name) and the database (cluster name).",None,"SHOW TABLES lists `iot-telemetry`."),
  ("If you did not run it in rehearsal, execute steps 0, 1 and 2 of flink/cloud-last-value.sql, one at a time.","open ~/iot-mqtt-confluent/flink/cloud-last-value.sql","Step 0 shows 5 rows with the fields populated."),
  ("Query the last value per sensor.","SELECT * FROM iot_last_value;","One row per sensor (sensor-001 to sensor-005), changing live. Show measured_at and received_at."),
  ("Stop the simulator and show the values freeze at the last one received.","pkill -f iot_producer.py","iot_last_value keeps each sensor's last reading. Restart the simulator to resume updates.")],
 "The last-value cache lives in the Cloud. The source can be stopped and the query keeps answering."),
("a9","Act 9","Wrap-up and cleanup",2,"Close the demo and leave the environment safe.",
 [("In Flink → Statements, stop the two statements and drop the tables.","DROP TABLE iot_last_value;\nDROP TABLE iot_telemetry_parsed;","Continuous statements consume CFUs and are billed while they run."),
  ("Stop the simulator and the bridge.","pkill -f iot_producer.py\npkill -f mqtt_to_ibmmq_bridge.py",None),
  ("Delete the Kafka and Flink API keys used and create new ones. The secrets went through chat during setup.",None,None)],
 "To close, show the Not covered list from the mapping and say what a next phase would bring."),
]

PREP = [
("Confirm the containers are up.","docker ps --format '{{.Names}}\\t{{.Status}}'","broker, connect, schema-registry, control-center, mosquitto and ibmmq Up."),
("Confirm the connectors.","curl -s localhost:8083/connectors/mqtt-iot-source/status\ncurl -s localhost:8083/connectors/ibmmq-iot-source/status","state RUNNING and tasks RUNNING on both."),
("Confirm the MQTT → IBM MQ bridge (required for path B).","pgrep -fl mqtt_to_ibmmq_bridge || (cd ~/iot-mqtt-confluent && nohup .venv/bin/python producer/mqtt_to_ibmmq_bridge.py >/dev/null 2>&1 &)","One bridge Python process listed."),
("Reset path B so the demo starts clean. If you created the iot-telemetry-2 mirror in a rehearsal, delete that mirror in the Cloud FIRST.",
 "docker exec ibmmq bash -c 'echo \"CLEAR QLOCAL(DEV.QUEUE.1)\" | runmqsc QM1'\ndocker exec broker kafka-topics --bootstrap-server broker:29092 --delete --topic iot-telemetry-2\ndocker exec broker kafka-topics --bootstrap-server broker:29092 --create --topic iot-telemetry-2 --partitions 1 --replication-factor 1",
 "Topic recreated empty and queue with CURDEPTH 0."),
("Confirm the link and the iot-telemetry mirror.","docker exec broker kafka-cluster-links --bootstrap-server broker:29092 --list","Link onprem-to-cloud ACTIVE. In the Cloud, the iot-telemetry mirror is Active."),
("Rehearse Flink once (steps 0, 1 and 2 of the SQL file). The SQL has not yet been validated on the Cloud.",None,"iot_last_value returns 5 rows. If the rehearsal left the statements running, reuse them in the demo."),
("Keep open: Control Center (localhost:9021), the IBM MQ console, Confluent Cloud and the Flink SQL workspace.",None,None),
("The simulator must be stopped when the audience arrives.","pkill -f iot_producer.py",None)]

PLANB = [
("Flink does not respond or the SQL fails","Show only step 0 (SELECT on the mirror) and describe the last-value cache. If step 2 fails with an ordering error, use the alternative in the SQL file."),
("Mirror will not create in the Cloud","Check that the link is ACTIVE on both sides. If the topic was recreated, the old mirror must be deleted first."),
("Path B has no data","Confirm the bridge is running and the queue has messages. Then that the ibmmq-iot-source connector is RUNNING."),
("Connect unavailable","Restart only the connect container. If it crashes on boot, check that the docker-connect-* topics have cleanup.policy=compact."),
("Never recreate the broker container","The cp-all-in-one broker logs live in /tmp inside the container. Recreating wipes topics and data."),
("IBM MQ slow","On an ARM Mac it runs emulated. Allow more startup time and avoid restarting it during the demo.")]

def pre(cmd):
    return f'<div class="code"><button class="copy" type="button" aria-label="Copy command">Copy</button><pre><code>{E(cmd)}</code></pre></div>'
def step_html(s):
    a,c,x=s; out=f'<li><div class="act">{E(a)}</div>'
    if c: out+=pre(c)
    if x: out+=f'<div class="exp"><span>Expected</span> {E(x)}</div>'
    return out+'</li>'

acts_html=""
for id_,tag,title,mins,goal,steps,say in ACTS:
    num=id_[1:]; derived=[r[0] for r in R if num in [x.strip() for x in r[3].split(",")]]
    refs="".join(f'<a class="ref" href="#r{n}">{n}</a>' for n in derived)
    acts_html+=f'''<section class="actsec" id="{id_}">
<header><span class="tag">{tag}</span><h3>{E(title)}</h3><span class="min">{mins} min</span></header>
<p class="goal">{E(goal)}</p>
<ol class="steps">{"".join(step_html(s) for s in steps)}</ol>
<p class="say"><span>What to say</span> {E(say)}</p>
{f'<p class="covers"><span>RFI items</span> {refs}</p>' if refs else ''}
</section>'''

total_min=sum(a[3] for a in ACTS)
prep_html=f'<ol class="steps">{"".join(step_html(s) for s in PREP)}</ol>'
planb_html="".join(f'<div class="pb"><strong>{E(a)}</strong><p>{E(b)}</p></div>' for a,b in PLANB)
rows=""
for n,t,s,a,o in R:
    acts=", ".join(f'<a href="#a{x.strip()}">{x.strip()}</a>' for x in a.split(",") if x.strip()) or "—"
    rows+=f'<tr id="r{n}" data-s="{s}"><td class="n">{n}</td><td>{E(t)}</td><td><span class="pill {s}">{LAB[s]}</span></td><td class="at">{acts}</td><td class="ob">{E(o)}</td></tr>\n'

LOGO=""
for ext,mime in (("svg","image/svg+xml"),("png","image/png"),("jpg","image/jpeg")):
    fp=os.path.join(HERE,"logo."+ext)
    if os.path.exists(fp):
        LOGO='<div class="brand"><img alt="Confluent" src="data:%s;base64,%s"></div>'%(mime,base64.b64encode(open(fp,"rb").read()).decode()); break
css=open(os.path.join(HERE,"style.css")).read()
js=open(os.path.join(HERE,"app.js")).read()

# o diagrama é reaproveitado do build.py (mesmos rótulos, traduzidos abaixo)
svg='''<svg viewBox="0 0 900 330" role="img" aria-label="Flow from the simulator to Flink in the Cloud, across ZONA IOT Local, ZONA DMZ, IT and Cloud zones">
<g class="z"><rect x="8" y="8" width="170" height="314" rx="8" class="zo"/><text x="20" y="30" class="zl">OT</text>
<rect x="190" y="8" width="190" height="314" rx="8" class="zi"/><text x="202" y="30" class="zl">ZONA DMZ</text>
<rect x="392" y="8" width="250" height="314" rx="8" class="zt"/><text x="404" y="30" class="zl">IT / data center</text>
<rect x="654" y="8" width="238" height="314" rx="8" class="zc"/><text x="666" y="30" class="zl">Cloud</text></g>
<g class="bx"><rect x="24" y="70" width="138" height="44" rx="6"/><text x="93" y="97" text-anchor="middle">Simulated sensors</text>
<rect x="24" y="190" width="138" height="44" rx="6"/><text x="93" y="217" text-anchor="middle">Mosquitto (MQTT)</text>
<rect x="206" y="226" width="158" height="44" rx="6"/><text x="285" y="253" text-anchor="middle">Bridge → IBM MQ</text>
<rect x="206" y="150" width="158" height="44" rx="6"/><text x="285" y="177" text-anchor="middle">IBM MQ (queue)</text>
<rect x="408" y="70" width="218" height="44" rx="6"/><text x="517" y="97" text-anchor="middle">iot-telemetry (A)</text>
<rect x="408" y="150" width="218" height="44" rx="6"/><text x="517" y="177" text-anchor="middle">iot-telemetry-2 (B)</text>
<rect x="408" y="240" width="218" height="44" rx="6"/><text x="517" y="267" text-anchor="middle">Connect · Control Center</text>
<rect x="670" y="70" width="206" height="44" rx="6"/><text x="773" y="97" text-anchor="middle">Mirror iot-telemetry</text>
<rect x="670" y="150" width="206" height="44" rx="6"/><text x="773" y="177" text-anchor="middle">Mirror iot-telemetry-2</text>
<rect x="670" y="240" width="206" height="44" rx="6"/><text x="773" y="267" text-anchor="middle">Flink: last value</text></g>
<g class="ar"><path d="M93 114 V190"/><path d="M162 212 H190 V248 H206"/><path d="M162 205 C185 205 185 92 408 92"/><path d="M285 226 V194"/><path d="M364 172 H408"/><path d="M626 92 H670"/><path d="M626 172 H670"/><path d="M773 114 V150" class="d"/><path d="M773 194 V240"/></g>
<text x="300" y="86" class="al">MQTT Source</text><text x="372" y="165" class="al">IBM MQ Source</text><text x="632" y="84" class="al">OUTBOUND link</text></svg>'''

doc=f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>IoT Demo Runbook</title>
<meta name="claude:search" content="Operational runbook for an IoT data demonstration: simulated sensors publish over MQTT through Mosquitto, IBM MQ and Confluent Platform, and replicate to Confluent Cloud with Flink. Includes preparation, nine acts with commands and expected results, a plan B and a mapping table of 75 RFI requirements. Also called a demo playbook or presenter guide. English version.">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Public+Sans:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap" rel="stylesheet">
<style>{css}</style></head><body>
<div class="wrap">
<nav class="toc" aria-label="Sections"><strong>Runbook</strong>
<a href="#resumo">Summary</a><a href="#arq">Architecture</a><a href="#vars">Addresses and access</a><a href="#prep">Preparation</a>
{"".join(f'<a href="#{a[0]}">{a[1]}: {E(a[2])}</a>' for a in ACTS)}
<a href="#planb">Plan B</a><a href="#depara">RFI mapping</a></nav>
<main>
<header class="top">{LOGO}<h1>IoT demo runbook</h1>
<p class="lede">MQTT reaches Confluent Platform directly and, through another path, passes through IBM MQ before becoming a topic. Both replicate to Confluent Cloud, where Flink computes the last value per sensor.</p>
<p class="byline">Author: <strong>Ronan Prado</strong></p>
<p class="meta">For the presenter · {total_min} min of script, plus 30 min of preparation · Local Docker environment and Confluent Cloud (Azure East US)</p></header>

<section id="resumo"><h2>Summary</h2>
<div class="sum">
<div class="tile D"><b>{CNT["D"]}</b><span>Demonstrated</span></div>
<div class="tile P"><b>{CNT["P"]}</b><span>Partial</span></div>
<div class="tile N"><b>{CNT["N"]}</b><span>Not covered</span></div>
<div class="tile T"><b>{len(R)}</b><span>RFI items</span></div></div>
<div class="warn"><strong>Before promising anything to the customer</strong>
<ul><li>The Flink SQL has not yet been validated on the Cloud. Rehearse the day before.</li>
<li>The ZONA IOT Local, ZONA DMZ and IT zones are logical: everything runs on one Docker network. Only the link to the Cloud is real.</li>
<li>The local broker is a single node: there is no high-availability demonstration.</li>
<li>The MQTT → IBM MQ bridge is a custom script. The demo IBM MQ has no MQ Telemetry.</li>
<li>The MQTT and IBM MQ connectors are commercial (30-day trial).</li></ul></div>
<p>Legend: <span class="pill D">Demonstrated</span> appears in the demo with a command or screen. <span class="pill P">Partial</span> appears only in part, with the caveat written down. <span class="pill N">Not covered</span> does not exist in the environment: answer in conversation or on a slide.</p></section>

<section id="arq"><h2>Architecture</h2>
<figure>{svg}
<figcaption>The arrows for A and B end at mirror topics created in the Cloud by the link. The link is opened from the local side.</figcaption></figure></section>

<section id="vars"><h2>Addresses and access</h2>
<div class="tw"><table class="kv"><tbody>
<tr><th>Control Center</th><td>http://localhost:9021</td></tr>
<tr><th>Connect REST</th><td>http://localhost:8083</td></tr>
<tr><th>IBM MQ console</th><td>https://localhost:9443/ibmmq/console (accept the certificate warning)</td></tr>
<tr><th>IBM MQ (local demo)</th><td>admin / passw0rd · application: app / passw0rd · QM1 · queue DEV.QUEUE.1 · channel DEV.APP.SVRCONN</td></tr>
<tr><th>Cloud: environment</th><td>env-XXXXXX</td></tr>
<tr><th>Cloud: Kafka cluster</th><td>lkc-XXXXXX (Dedicated, Azure East US)</td></tr>
<tr><th>Cloud: Flink compute pool</th><td>lfcp-XXXXXX</td></tr>
<tr><th>Cluster Linking</th><td>onprem-to-cloud · source cluster SOURCE_CLUSTER_ID</td></tr>
<tr><th>Cloud credentials</th><td>API keys are not in this document. Use your own.</td></tr>
</tbody></table></div></section>

<section id="prep"><h2>Preparation (30 min before)</h2>{prep_html}</section>

<h2 class="h2s">Script</h2>
{acts_html}

<section id="planb"><h2>Plan B</h2><div class="pbs">{planb_html}</div></section>

<section id="depara"><h2>RFI mapping</h2>
<p>Each row is one RFI requirement, in list order. The Act column says where to show it. Click an act number to jump to the script.</p>
<div class="filters" role="group" aria-label="Filter by status">
<button type="button" class="chip on" data-f="all">All ({len(R)})</button>
<button type="button" class="chip" data-f="D">Demonstrated ({CNT["D"]})</button>
<button type="button" class="chip" data-f="P">Partial ({CNT["P"]})</button>
<button type="button" class="chip" data-f="N">Not covered ({CNT["N"]})</button></div>
<div class="tw"><table class="rfi"><thead><tr><th>#</th><th>Requirement</th><th>Status</th><th>Act</th><th>How it shows up, or why not</th></tr></thead>
<tbody>
{rows}</tbody></table></div></section>
</main></div>
<script>{js.replace("Copiado","Copied").replace("Selecionado","Selected")}</script></body></html>'''
open(os.path.join(HERE,"index-en.html"),"w").write(doc)
print(dict(CNT),len(R),total_min,len(doc))
