import html, collections
E = html.escape

# ---------- De-para RFI: (n, requisito, status D/P/N, atos, observacao) ----------
R = [
(1,"Arquitetura distribuída por zonas (OT, IDMZ, IT/DC, cloud)","P","1","Zonas lógicas numa única rede Docker; a cloud é real (Confluent Cloud, Azure)."),
(2,"Modo read-only para sistemas críticos de controle","P","1","Fluxo é só de leitura/publicação; não existe caminho de escrita. Não há controle de acesso impondo isso no OT simulado."),
(3,"Comando/escrita em OT opcional, segregado, desabilitado e aprovado","N","1","Não implementado. Resposta em conversa: nenhum conector de escrita para OT foi criado."),
(4,"Sem acesso direto de consumidores corporativos ao OT","P","1, 2","Consumidores leem do Kafka, IBM MQ e Cloud, nunca do simulador/Mosquitto. Sem firewall real entre zonas."),
(5,"Implantação híbrida (appliance/VM na OT, containers/OpenShift em IDMZ/IT)","P","1, 7","Híbrido on-prem (Docker) + cloud demonstrado. OpenShift não."),
(6,"Expansão incremental por planta, área, linha ou caso de uso","P","2","Dá para aumentar sensores (--devices) e adicionar conectores sem redesenho. Não demonstra plantas distintas."),
(7,"Ingestão tempo real, quase real, batch, eventos e logs, com política por fonte","P","2","Só tempo real/eventos. Batch, logs e políticas de frequência por fonte não."),
(8,"Último valor conhecido via cache controlado","P","8","Tabela iot_last_value no Flink da Cloud. Ensaiar: o SQL ainda não foi validado."),
(9,"Rate limiting, backpressure, prioridades, batching, buffering, store-and-forward","P","3","Buffering e store-and-forward demonstrados (fila IBM MQ). Rate limiting, backpressure e prioridades não."),
(10,"MQTT / MQTT Sparkplug B","P","2","MQTT sim (Mosquitto + MQTT Source). Payload é JSON, não Sparkplug B."),
(11,"Controles compensatórios para protocolos sem criptografia/autenticação","N","","Não coberto. Mosquitto está anônimo e sem TLS."),
(12,"REST, AMQP, protocolo Kafka, WebSockets, conectores de bancos","P","2, 6, 7","Kafka, MQTT, JMS/IBM MQ e REST (Connect e Cloud) demonstrados. AMQP, WebSocket e bancos não."),
(13,"Integração com Apache Kafka (publicar e consumir)","D","2","Confluent Platform local e Confluent Cloud."),
(14,"Processamento de dados em streaming","P","8","Flink SQL na Cloud. Ensaiar: ainda não validado."),
(15,"Reduzir integrações ponto a ponto (publish/subscribe)","D","2","Um dado publicado, vários consumidores e caminhos."),
(16,"Produtores publicam sem conhecer consumidores","D","2","O simulador só conhece o tópico MQTT."),
(17,"Múltiplos consumidores do mesmo dado sem sobrecarregar a fonte","D","2","Dois consumer groups lendo iot-telemetry; a fonte publica uma vez."),
(18,"Request/reply e consulta síncrona por serviços intermediários","N","","Não coberto."),
(19,"Retenção, replay, último valor, filas, tópicos persistentes, consumidor indisponível","D","3, 4, 8","Retenção, replay, fila e consumidor parado demonstrados. Último valor via Flink (ver item 8)."),
(20,"Kafka ou equivalente para publicação, consumo, streaming, retenção e reprocessamento","D","2, 4","Kafka como barramento de eventos."),
(21,"Comunicação baseada em eventos","D","2","Telemetria publicada como eventos."),
(22,"Arquitetura orientada a eventos (EDA)","D","2, 3","Fluxo inteiro é orientado a eventos."),
(23,"Consulta sob demanda (pull) e recebimento de eventos (push), mediados na IDMZ/IT","P","8","Push demonstrado. Pull sob demanda só como SELECT na tabela de último valor."),
(24,"Separar dado bruto, tratado, contextualizado, agregado, calculado e publicado","P","8","Bruto (iot-telemetry), tratado (iot_telemetry_parsed) e último valor. Sem camadas contextualizada e agregada."),
(25,"Preservar payload original e registrar transformações","P","2, 8","Payload original preservado no tópico bruto. A transformação do SMT está declarada no JSON do conector; não há registro de auditoria."),
(26,"Padronizar nomes, unidades, estruturas, hierarquias, tipos e metadados","P","8","O Flink padroniza campos e tipos. Sem padronização de unidades ou hierarquia."),
(27,"Schema Registry (versionamento, validação, compatibilidade)","P","","Componente presente no ambiente, mas sem schemas registrados nem validação."),
(28,"Mensagem fora do padrão rejeitada, marcada ou enviada a quarentena/DLQ","N","","Não implementado. Rascunho em Flink SQL ainda por escrever."),
(29,"Indicadores de qualidade; atraso, duplicidade, perda, reordenação, lacunas","P","5","Mostra atraso entre medição e recepção. Sem indicadores de qualidade nem detecção de duplicidade."),
(30,"Domínio com dono, custodiante, classificação, política, consumidores e SLA","N","","Não coberto."),
(31,"Fluxo de aprovação de acesso antes do provisionamento","N","","Não coberto."),
(32,"Linhagem do dado da origem ao consumo","N","","Não verificado. Stream Lineage da Cloud depende de Stream Governance habilitado."),
(33,"Trilha de auditoria de modelos, permissões, conectores, tópicos e schemas","N","","Não coberto. Audit logs da Cloud existem, mas não foram configurados nem mostrados."),
(34,"Segmentação de rede OT/IDMZ/IT; zonas e conduítes","P","1","Segmentação só lógica (Docker)."),
(35,"Bloquear tráfego não autorizado por padrão","N","","Não coberto."),
(36,"Autenticação forte para usuários, aplicações, dispositivos e brokers","P","7","Só no link com a Cloud (API key sobre TLS). MQTT anônimo, Kafka local sem autenticação."),
(37,"Integração com AD, Entra ID, LDAP, SAML ou OIDC","N","","Não coberto."),
(38,"Certificados, TLS/mTLS, gestão de chaves e rotação de segredos","P","7","TLS no link para a Cloud. Sem mTLS e sem rotação automática."),
(39,"RBAC/ABAC granular por tópico, ativo, domínio e classificação","N","","Não coberto no ambiente local."),
(40,"Criptografia em repouso e cofre para segredos","N","","Não coberto. Segredos estão em arquivos locais."),
(41,"Logs de acesso e mudanças enviados ao SIEM/SOC","N","","Não coberto."),
(42,"Componentes específicos para IDMZ (controle, inspeção, filtragem, cache, buffering)","P","1, 3","IBM MQ faz o papel de camada intermediária e buffer. Sem inspeção nem filtragem."),
(43,"Fluxo OT → IDMZ → IT; inverso só se aprovado","D","1, 7","Link source-initiated (OUTBOUND): a Cloud não inicia conexão para a rede local."),
(44,"Brokers/gateways dedicados por zona, com políticas independentes","P","1","Mosquitto (OT), IBM MQ (IDMZ), Kafka (IT). Políticas independentes não configuradas."),
(45,"IDMZ com cache, buffering e store-and-forward","D","3","Fila do IBM MQ acumula mensagens com o consumidor parado."),
(46,"Alto throughput (tags, eventos, tópicos, conexões)","N","","Sem teste de carga. Ambiente é de demonstração."),
(47,"Baixa latência, prioridade e isolamento de workloads","N","","Não coberto."),
(48,"Escalabilidade horizontal, cluster, balanceamento, sem ponto único de falha","N","","Broker único. Responder em conversa/arquitetura."),
(49,"Alta disponibilidade e failover automático","N","","Não demonstrável com 1 broker."),
(50,"Preservar mensagens em indisponibilidade; operação local autônoma","P","3","Preservação demonstrada na fila. Operação autônoma sem a Cloud não foi testada."),
(51,"Backup, restauração e DR com RPO/RTO","N","","Não coberto. Aviso: os dados do broker local não sobrevivem à recriação do container."),
(52,"Retenção configurável por tópico e tipo de dado","D","4","retention.ms alterado por tópico."),
(53,"Replay e reprocessamento sem sobrecarregar a fonte","D","4","Novo consumer group lê o histórico retido."),
(54,"Mecanismos de reprocessamento em caso de falha","P","3, 4","Reset de offsets e releitura. Sem DLQ."),
(55,"Monitorar conectores, filas, brokers, consumers, throughput e latência","P","6","Control Center. Sem CPU/memória/disco por nó."),
(56,"Alertas proativos","N","","Sem regras de alerta configuradas."),
(57,"Rastreamento ponta a ponta de mensagens","P","5, 6","Seguimos a mesma leitura (device_id, measured_at) por todos os caminhos. Sem trace ID."),
(58,"Dev/Homolog/Produção, testes, rollback e manutenção sem parada","N","","Não coberto."),
(59,"Logs detalhados de execução das integrações","P","6","Logs de conector e de container. Sem coleta centralizada."),
(60,"Modular, desacoplado e declarativo","D","2, 6","Conectores como JSON e infraestrutura em compose."),
(61,"Versionamento de configs, conectores e transformações; GitOps","P","6","Arquivos versionáveis, mas a pasta ainda não está em repositório git."),
(62,"APIs administrativas e documentação","D","6, 7","REST do Connect e REST da Cloud (link e mirror)."),
(63,"Minimizar customização proprietária; explicitar dependências comerciais","P","1","Conectores MQTT e IBM MQ são comerciais (trial de 30 dias). A ponte MQTT → IBM MQ é um script próprio."),
(64,"APIs/produtos de dados governados por catálogo","N","","Não coberto."),
(65,"Publicação para nuvem pública, privada ou híbrida","D","7","On-prem → Confluent Cloud (Azure East US)."),
(66,"APIM, ADF ou equivalentes como camadas complementares","N","","Não coberto."),
(67,"Compatível com OpenShift","N","","Não demonstrável. Responder em conversa (Confluent for Kubernetes)."),
(68,"Escopo padrão: leitura e publicação segura","D","1","Nenhuma escrita em OT."),
(69,"Dados pesados fora do barramento principal","N","","Não coberto."),
(70,"Transformação, enriquecimento e validação durante o streaming","P","8","Flink (parsing e último valor). Sem enriquecimento nem validação."),
(71,"Replicação geográfica assíncrona ou síncrona entre regiões","D","7","Cluster Linking assíncrono, on-prem → Azure East US."),
(72,"Classes de garantia de entrega (alta frequência, estado, evento)","N","","Não coberto."),
(73,"Ciclo de vida de contratos e schemas versionados","N","","Não coberto."),
(74,"Observabilidade da informação (silêncio, atraso, drift, teste sintético)","N","","Não coberto. Detecção de silêncio é o próximo item candidato."),
(75,"Integridade temporal (instante de medição ≠ publicação ≠ recepção)","D","5","Campo timestamp no JSON (origem) contra CreateTime do Kafka (recepção). Sincronismo do relógio do produtor não."),
]
CNT = collections.Counter(r[2] for r in R)
LAB = {"D":"Demonstrado","P":"Parcial","N":"Não coberto"}

# ---------- Atos ----------
# cada passo: (acao, comando|None, esperado|None)
ACTS = [
("a1","Ato 1","Contexto: arquitetura e zonas",5,"Apresentar o desenho e provar que a Cloud não alcança a rede local.",
 [("Mostre o diagrama da seção Arquitetura e nomeie as quatro zonas.",None,None),
  ("Mostre que o link é iniciado pelo lado local (sem conexão de entrada).",
   "grep -E 'link.mode|connection.mode|bootstrap' ~/iot-mqtt-confluent/cloud-link/source-link.config\ndocker exec broker kafka-cluster-links --bootstrap-server broker:29092 --list",
   "link.mode=SOURCE e connection.mode=OUTBOUND. O link onprem-to-cloud aparece com state ACTIVE."),
  ("Diga o que o ambiente não faz: sem escrita em OT, zonas só lógicas, broker único.",None,None)],
 "O simulador só publica. Nada escreve de volta no OT. Quem abre a conexão para a nuvem é o cluster local.","1, 2, 3, 4, 5, 34, 43, 44, 63, 68"),
("a2","Ato 2","Ingestão MQTT e publish/subscribe",8,"Mostrar os dois caminhos e o fan-out para vários consumidores.",
 [("Inicie os sensores em um terminal.",
   "cd ~/iot-mqtt-confluent && .venv/bin/python producer/iot_producer.py --devices 5 --interval 1",
   "Uma linha JSON por sensor por segundo, no tópico iot/sensors/<id>/telemetry."),
  ("Caminho A (MQTT direto): no Control Center, abra o tópico iot-telemetry, aba Messages.",None,"Mensagens novas a cada segundo, com o mesmo JSON do terminal."),
  ("Caminho B (MQTT → IBM MQ → Kafka): abra o tópico iot-telemetry-2.",None,"Os mesmos dados chegam por outro caminho."),
  ("Fan-out: abra dois terminais, cada um com um consumer group diferente, lendo o mesmo tópico.",
   "docker exec broker kafka-console-consumer --bootstrap-server broker:29092 --topic iot-telemetry --group analytics\ndocker exec broker kafka-console-consumer --bootstrap-server broker:29092 --topic iot-telemetry --group historiador",
   "Os dois recebem tudo. O simulador continua publicando uma vez só."),
  ("Para provar a expansão incremental, se quiser, reinicie o simulador com mais sensores.",
   "pkill -f iot_producer.py; cd ~/iot-mqtt-confluent && .venv/bin/python producer/iot_producer.py --devices 8 --interval 1",
   "sensor-006 a sensor-008 aparecem sem alterar nenhum conector.")],
 "O produtor não conhece ninguém. Cada consumidor assina o que precisa.","4, 6, 7, 10, 12, 13, 15, 16, 17, 20, 21, 22, 25, 60"),
("a3","Ato 3","Buffer e store-and-forward",7,"Mostrar que a fila retém mensagens quando o consumidor está parado.",
 [("Pause o conector que lê o IBM MQ.","curl -X PUT localhost:8083/connectors/ibmmq-iot-source/pause","Resposta vazia (HTTP 202)."),
  ("Consulte a profundidade da fila algumas vezes.",
   "docker exec ibmmq bash -c 'echo \"DISPLAY QLOCAL(DEV.QUEUE.1) CURDEPTH\" | runmqsc QM1'",
   "CURDEPTH cresce a cada consulta. Nenhuma mensagem se perde."),
  ("No console do IBM MQ (https://localhost:9443/ibmmq/console), abra a fila DEV.QUEUE.1 e mostre as mensagens retidas.",None,"As leituras JSON aparecem na fila."),
  ("Retome o conector.","curl -X PUT localhost:8083/connectors/ibmmq-iot-source/resume","O tópico iot-telemetry-2 recebe a rajada acumulada e a fila volta a zero.")],
 "A fila é o buffer da IDMZ. O consumidor volta e nada foi perdido.","9, 19, 22, 42, 45, 50, 54"),
("a4","Ato 4","Retenção e replay",5,"Mostrar retenção por tópico e reprocessamento sem tocar na fonte.",
 [("Ajuste a retenção do tópico para 7 dias.",
   "docker exec broker kafka-configs --bootstrap-server broker:29092 --entity-type topics --entity-name iot-telemetry --alter --add-config retention.ms=604800000",
   "Completed updating config for topic iot-telemetry."),
  ("Releia o histórico com um consumer group novo.",
   "docker exec broker kafka-console-consumer --bootstrap-server broker:29092 --topic iot-telemetry --from-beginning --group reprocessamento --max-messages 5",
   "As primeiras 5 mensagens retidas, sem consultar o simulador."),
  ("Opcional: volte um consumer group a um horário.",
   "docker exec broker kafka-consumer-groups --bootstrap-server broker:29092 --group analytics --topic iot-telemetry --reset-offsets --to-datetime 2026-12-09T00:00:00.000 --dry-run",
   "Mostra os offsets que seriam aplicados. Troque a data por uma de hoje. Tire o --dry-run e adicione --execute para aplicar (o grupo precisa estar parado).")],
 "A retenção é uma política do tópico. O replay lê do barramento, não da fonte.","19, 20, 52, 53, 54"),
("a5","Ato 5","Integridade temporal",3,"Separar o instante da medição do instante de recepção.",
 [("Leia mensagens com o timestamp do Kafka.",
   "docker exec broker kafka-console-consumer --bootstrap-server broker:29092 --topic iot-telemetry --property print.timestamp=true --max-messages 3",
   "CreateTime:… antes do JSON. Compare com o campo timestamp dentro do JSON.")],
 "O campo timestamp do JSON é a medição na origem. O CreateTime é a recepção no Kafka. São valores distintos.","29, 57, 75"),
("a6","Ato 6","Observabilidade e administração",4,"Mostrar saúde, lag e a API administrativa.",
 [("No Control Center, abra Connect e mostre os dois conectores RUNNING; depois Topics, para ver throughput.",None,"mqtt-iot-source e ibmmq-iot-source em RUNNING."),
  ("Mostre o lag dos consumer groups.",
   "docker exec broker kafka-consumer-groups --bootstrap-server broker:29092 --describe --group analytics",
   "Colunas LAG por partição."),
  ("Mostre que a configuração é declarativa e administrada por API.",
   "cat ~/iot-mqtt-confluent/mqtt-source-connector.json\ncurl -s localhost:8083/connectors/mqtt-iot-source/status",
   "Um JSON descreve o conector. A mesma API cria, pausa e consulta.")],
 "Tudo o que configuramos está em arquivos e é criado por chamada de API.","12, 55, 57, 59, 60, 61, 62"),
("a7","Ato 7","Cloud: Cluster Linking e mirror",7,"Mostrar a replicação para a Confluent Cloud e criar um mirror ao vivo.",
 [("No console da Cloud (environment env-XXXXXX, cluster lkc-XXXXXX), abra Topics e o tópico iot-telemetry.",None,"Tópico marcado como mirror, recebendo mensagens ao vivo."),
  ("Abra Cluster Linking e o link onprem-to-cloud.",None,"Estado Active, com os mirror topics listados."),
  ("Crie ao vivo o mirror de iot-telemetry-2 (Cluster Linking → onprem-to-cloud → Mirror topics → adicionar).",None,"iot-telemetry-2 aparece como mirror e passa a receber dados."),
  ("Mostre as mensagens do novo mirror na aba Messages.",None,"Mesmo JSON do caminho B, agora na Cloud.")],
 "A replicação é assíncrona, de uma região de origem para a Azure East US, e iniciada pelo lado local.","5, 12, 36, 38, 43, 62, 65, 71"),
("a8","Ato 8","Streaming na Cloud com Flink",8,"Mostrar o cache de último valor por sensor, calculado na Cloud.",
 [("Abra Flink → compute pool lfcp-XXXXXX → SQL workspace. Escolha o catálogo (nome do environment) e o database (nome do cluster).",None,"SHOW TABLES lista `iot-telemetry`."),
  ("Se não rodou no ensaio, execute os passos 0, 1 e 2 do arquivo flink/cloud-last-value.sql, um por vez.","open ~/iot-mqtt-confluent/flink/cloud-last-value.sql","Passo 0 mostra 5 linhas com os campos preenchidos."),
  ("Consulte o último valor por sensor.","SELECT * FROM iot_last_value;","Uma linha por sensor (sensor-001 a sensor-005), mudando ao vivo. Mostre measured_at e received_at."),
  ("Pare o simulador e mostre que os valores congelam no último recebido.","pkill -f iot_producer.py","iot_last_value mantém a última leitura de cada sensor. Religue o simulador para voltar a atualizar.")],
 "O cache de último valor vive na Cloud. A fonte pode estar parada e a consulta continua respondendo.","8, 14, 19, 23, 24, 25, 26, 70"),
("a9","Ato 9","Encerramento e limpeza",2,"Fechar a demo e deixar o ambiente seguro.",
 [("Em Flink → Statements, pare os dois statements e apague as tabelas.","DROP TABLE iot_last_value;\nDROP TABLE iot_telemetry_parsed;","Os statements contínuos consomem CFUs e são cobrados enquanto rodam."),
  ("Pare o simulador e a ponte.","pkill -f iot_producer.py\npkill -f mqtt_to_ibmmq_bridge.py",None),
  ("Apague as API keys de Kafka e de Flink usadas e crie novas. Os secrets passaram pelo chat durante o preparo.",None,None)],
 "Para fechar, mostre a lista Não coberto do de-para e diga o que viria numa próxima fase.","")]

PREP = [
("Confirme que os containers estão de pé.","docker ps --format '{{.Names}}\\t{{.Status}}'","broker, connect, schema-registry, control-center, mosquitto e ibmmq em Up."),
("Confirme os conectores.","curl -s localhost:8083/connectors/mqtt-iot-source/status\ncurl -s localhost:8083/connectors/ibmmq-iot-source/status","state RUNNING e tasks RUNNING nos dois."),
("Confirme a ponte MQTT → IBM MQ (necessária para o caminho B).","pgrep -fl mqtt_to_ibmmq_bridge || (cd ~/iot-mqtt-confluent && nohup .venv/bin/python producer/mqtt_to_ibmmq_bridge.py >/dev/null 2>&1 &)","Um processo Python da ponte listado."),
("Zere o caminho B para a demo começar limpa. Se já criou o mirror de iot-telemetry-2 num ensaio, apague esse mirror na Cloud ANTES.",
 "docker exec ibmmq bash -c 'echo \"CLEAR QLOCAL(DEV.QUEUE.1)\" | runmqsc QM1'\ndocker exec broker kafka-topics --bootstrap-server broker:29092 --delete --topic iot-telemetry-2\ndocker exec broker kafka-topics --bootstrap-server broker:29092 --create --topic iot-telemetry-2 --partitions 1 --replication-factor 1",
 "Tópico recriado vazio e fila com CURDEPTH 0."),
("Confirme o link e o mirror iot-telemetry.","docker exec broker kafka-cluster-links --bootstrap-server broker:29092 --list","Link onprem-to-cloud ACTIVE. Na Cloud, o mirror iot-telemetry está Active."),
("Ensaie o Flink uma vez (Passos 0, 1 e 2 do arquivo SQL). O SQL ainda não foi validado na Cloud.",None,"iot_last_value devolve 5 linhas. Se o ensaio deixou os statements rodando, reaproveite-os na demo."),
("Deixe abertas: Control Center (localhost:9021), console do IBM MQ, Confluent Cloud e o SQL workspace do Flink.",None,None),
("O simulador deve estar parado quando o público entrar.","pkill -f iot_producer.py",None)]

PLANB = [
("Flink não responde ou o SQL falha","Mostre só o Passo 0 (SELECT sobre o mirror) e descreva o cache de último valor. Se for erro de ordenação no Passo 2, use a alternativa do arquivo SQL."),
("Mirror não cria na Cloud","Confira se o link está ACTIVE nos dois lados. Se o tópico foi recriado, o mirror antigo precisa ser apagado antes."),
("Caminho B sem dados","Confirme que a ponte está rodando e que a fila tem mensagens. Depois, que o conector ibmmq-iot-source está RUNNING."),
("Connect indisponível","Reinicie só o container connect. Se ele cair no boot, verifique se os tópicos docker-connect-* têm cleanup.policy=compact."),
("Nunca recrie o container broker","Os logs do broker do cp-all-in-one ficam em /tmp dentro do container. Recriar apaga tópicos e dados."),
("IBM MQ lento","Em Mac ARM ele roda emulado. Dê mais tempo na subida e evite reiniciá-lo durante a demo.")]

def pre(cmd):
    return f'<div class="code"><button class="copy" type="button" aria-label="Copiar comando">Copiar</button><pre><code>{E(cmd)}</code></pre></div>'

def step_html(i, s):
    a, c, x = s
    out = f'<li><div class="act">{E(a)}</div>'
    if c: out += pre(c)
    if x: out += f'<div class="exp"><span>Esperado</span> {E(x)}</div>'
    return out + '</li>'

acts_html = ""
for id_, tag, title, mins, goal, steps, say, rfi in ACTS:
    num = id_[1:]
    derived = [r[0] for r in R if num in [x.strip() for x in r[3].split(",")]]
    refs = "".join(f'<a class="ref" href="#r{n}">{n}</a>' for n in derived)
    acts_html += f'''<section class="actsec" id="{id_}">
<header><span class="tag">{tag}</span><h3>{E(title)}</h3><span class="min">{mins} min</span></header>
<p class="goal">{E(goal)}</p>
<ol class="steps">{"".join(step_html(i,s) for i,s in enumerate(steps))}</ol>
<p class="say"><span>O que dizer</span> {E(say)}</p>
{f'<p class="covers"><span>Itens do RFI</span> {refs}</p>' if refs else ''}
</section>'''

total_min = sum(a[3] for a in ACTS)
prep_html = f'<ol class="steps">{"".join(step_html(i,s) for i,s in enumerate(PREP))}</ol>'
planb_html = "".join(f'<div class="pb"><strong>{E(a)}</strong><p>{E(b)}</p></div>' for a,b in PLANB)

rows = ""
for n, t, s, a, o in R:
    acts = ", ".join(f'<a href="#a{x.strip()}">{x.strip()}</a>' for x in a.split(",") if x.strip()) or "—"
    rows += f'<tr id="r{n}" data-s="{s}"><td class="n">{n}</td><td>{E(t)}</td><td><span class="pill {s}">{LAB[s]}</span></td><td class="at">{acts}</td><td class="ob">{E(o)}</td></tr>\n'

import base64, os
LOGO=""
for ext,mime in (("svg","image/svg+xml"),("png","image/png"),("jpg","image/jpeg")):
    fp=__file__.replace("build.py","logo."+ext)
    if os.path.exists(fp):
        LOGO='<div class="brand"><img alt="Confluent" src="data:%s;base64,%s"></div>' % (mime, base64.b64encode(open(fp,"rb").read()).decode())
        break
css = open(__file__.replace("build.py","style.css")).read()
js = open(__file__.replace("build.py","app.js")).read()
doc = f'''<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Runbook Demo IoT</title>
<meta name="claude:search" content="Roteiro operacional de uma demonstração de dados IoT: sensores simulados publicam via MQTT, passam por Mosquitto, IBM MQ e Confluent Platform, e replicam para a Confluent Cloud com Flink. Traz preparação, nove atos com comandos e resultados esperados, plano B e uma tabela de-para com 75 requisitos de um RFI. Também chamado de playbook de demo ou guia do apresentador.">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Public+Sans:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap" rel="stylesheet">
<style>{css}</style></head><body>
<div class="wrap">
<nav class="toc" aria-label="Seções"><strong>Runbook</strong>
<a href="#resumo">Resumo</a><a href="#arq">Arquitetura</a><a href="#vars">Endereços e acessos</a><a href="#prep">Preparação</a>
{"".join(f'<a href="#{a[0]}">{a[1]}: {E(a[2])}</a>' for a in ACTS)}
<a href="#planb">Plano B</a><a href="#depara">De-para RFI</a></nav>
<main>
<header class="top">{LOGO}<h1>Runbook da demo IoT</h1>
<p class="lede">MQTT chega direto ao Confluent Platform e, por outro caminho, passa pelo IBM MQ antes de virar tópico. Os dois replicam para a Confluent Cloud, onde o Flink calcula o último valor por sensor.</p>
<p class="byline">Autor: <strong>Ronan Prado</strong></p>
<p class="meta">Para quem apresenta · {total_min} min de roteiro, mais 30 min de preparação · Ambiente local em Docker e Confluent Cloud (Azure East US)</p></header>

<section id="resumo"><h2>Resumo</h2>
<div class="sum">
<div class="tile D"><b>{CNT["D"]}</b><span>Demonstrado</span></div>
<div class="tile P"><b>{CNT["P"]}</b><span>Parcial</span></div>
<div class="tile N"><b>{CNT["N"]}</b><span>Não coberto</span></div>
<div class="tile T"><b>{len(R)}</b><span>Itens do RFI</span></div></div>
<div class="warn"><strong>Antes de prometer ao cliente</strong>
<ul><li>O SQL do Flink ainda não foi validado na Cloud. Ensaie na véspera.</li>
<li>As zonas OT, IDMZ e IT são lógicas: tudo roda em uma rede Docker. Só o link para a Cloud é real.</li>
<li>O broker local é único: não há demonstração de alta disponibilidade.</li>
<li>A ponte MQTT → IBM MQ é um script próprio. O IBM MQ da demo não tem MQ Telemetry.</li>
<li>Os conectores MQTT e IBM MQ são comerciais (trial de 30 dias).</li></ul></div>
<p>Legenda: <span class="pill D">Demonstrado</span> aparece na demo com comando ou tela. <span class="pill P">Parcial</span> aparece só em parte, com a ressalva escrita. <span class="pill N">Não coberto</span> não existe no ambiente: responda em conversa ou slide.</p></section>

<section id="arq"><h2>Arquitetura</h2>
<figure><svg viewBox="0 0 900 330" role="img" aria-label="Fluxo do simulador ao Flink na Cloud, passando por zonas OT, IDMZ, IT e Cloud">
<g class="z"><rect x="8" y="8" width="170" height="314" rx="8" class="zo"/><text x="20" y="30" class="zl">OT</text>
<rect x="190" y="8" width="190" height="314" rx="8" class="zi"/><text x="202" y="30" class="zl">IDMZ</text>
<rect x="392" y="8" width="250" height="314" rx="8" class="zt"/><text x="404" y="30" class="zl">IT / data center</text>
<rect x="654" y="8" width="238" height="314" rx="8" class="zc"/><text x="666" y="30" class="zl">Cloud</text></g>
<g class="bx"><rect x="24" y="70" width="138" height="44" rx="6"/><text x="93" y="97" text-anchor="middle">Sensores simulados</text>
<rect x="24" y="190" width="138" height="44" rx="6"/><text x="93" y="217" text-anchor="middle">Mosquitto (MQTT)</text>
<rect x="206" y="226" width="158" height="44" rx="6"/><text x="285" y="253" text-anchor="middle">Ponte → IBM MQ</text>
<rect x="206" y="150" width="158" height="44" rx="6"/><text x="285" y="177" text-anchor="middle">IBM MQ (fila)</text>
<rect x="408" y="70" width="218" height="44" rx="6"/><text x="517" y="97" text-anchor="middle">iot-telemetry (A)</text>
<rect x="408" y="150" width="218" height="44" rx="6"/><text x="517" y="177" text-anchor="middle">iot-telemetry-2 (B)</text>
<rect x="408" y="240" width="218" height="44" rx="6"/><text x="517" y="267" text-anchor="middle">Connect · Control Center</text>
<rect x="670" y="70" width="206" height="44" rx="6"/><text x="773" y="97" text-anchor="middle">Mirror iot-telemetry</text>
<rect x="670" y="150" width="206" height="44" rx="6"/><text x="773" y="177" text-anchor="middle">Mirror iot-telemetry-2</text>
<rect x="670" y="240" width="206" height="44" rx="6"/><text x="773" y="267" text-anchor="middle">Flink: último valor</text></g>
<g class="ar"><path d="M93 114 V190"/><path d="M162 212 H190 V248 H206"/><path d="M162 205 C185 205 185 92 408 92"/><path d="M285 226 V194"/><path d="M364 172 H408"/><path d="M626 92 H670"/><path d="M626 172 H670"/><path d="M773 114 V150" class="d"/><path d="M773 194 V240"/></g>
<text x="300" y="86" class="al">MQTT Source</text><text x="372" y="165" class="al">IBM MQ Source</text><text x="632" y="84" class="al">link OUTBOUND</text></svg>
<figcaption>As setas de A e B terminam em mirror topics criados na Cloud pelo link. O link é aberto pelo lado local.</figcaption></figure></section>

<section id="vars"><h2>Endereços e acessos</h2>
<div class="tw"><table class="kv"><tbody>
<tr><th>Control Center</th><td>http://localhost:9021</td></tr>
<tr><th>Connect REST</th><td>http://localhost:8083</td></tr>
<tr><th>Console IBM MQ</th><td>https://localhost:9443/ibmmq/console (aceite o aviso de certificado)</td></tr>
<tr><th>IBM MQ (demo local)</th><td>admin / passw0rd · aplicação: app / passw0rd · QM1 · fila DEV.QUEUE.1 · canal DEV.APP.SVRCONN</td></tr>
<tr><th>Cloud: environment</th><td>env-XXXXXX</td></tr>
<tr><th>Cloud: cluster Kafka</th><td>lkc-XXXXXX (Dedicated, Azure East US)</td></tr>
<tr><th>Cloud: compute pool Flink</th><td>lfcp-XXXXXX</td></tr>
<tr><th>Cluster Linking</th><td>onprem-to-cloud · cluster de origem SOURCE_CLUSTER_ID</td></tr>
<tr><th>Credenciais da Cloud</th><td>API keys não ficam neste documento. Use as suas.</td></tr>
</tbody></table></div></section>

<section id="prep"><h2>Preparação (30 min antes)</h2>{prep_html}</section>

<h2 class="h2s">Roteiro</h2>
{acts_html}

<section id="planb"><h2>Plano B</h2><div class="pbs">{planb_html}</div></section>

<section id="depara"><h2>De-para com o RFI</h2>
<p>Cada linha é um requisito do RFI, na ordem da lista. A coluna Ato aponta onde mostrar. Clique no número do ato para ir ao roteiro.</p>
<div class="filters" role="group" aria-label="Filtrar por status">
<button type="button" class="chip on" data-f="all">Todos ({len(R)})</button>
<button type="button" class="chip" data-f="D">Demonstrado ({CNT["D"]})</button>
<button type="button" class="chip" data-f="P">Parcial ({CNT["P"]})</button>
<button type="button" class="chip" data-f="N">Não coberto ({CNT["N"]})</button></div>
<div class="tw"><table class="rfi"><thead><tr><th>#</th><th>Requisito</th><th>Status</th><th>Ato</th><th>Como aparece, ou por que não</th></tr></thead>
<tbody>
{rows}</tbody></table></div></section>
</main></div>
<script>{js}</script></body></html>'''
open(__file__.replace("build.py","index.html"),"w").write(doc)
print(dict(CNT), len(R), total_min, len(doc))
