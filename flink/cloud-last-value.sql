-- Confluent Cloud for Apache Flink (SQL workspace). Rode UMA instrução por vez, na ordem.
-- Confirmado: o mirror topic `iot-telemetry` aparece como key BYTES, val BYTES (sem schema).
-- Ainda NAO validado: $rowtime, 'changelog.mode'='upsert' e o CTAS (precisa de Schema Registry no environment).

-- PASSO 0: teste de parsing (so leitura, nada e criado). Deve mostrar 5 linhas com colunas preenchidas.
SELECT
  JSON_VALUE(CAST(val AS STRING), '$.device_id')                     AS device_id,
  JSON_VALUE(CAST(val AS STRING), '$.timestamp')                     AS measured_at,
  CAST(JSON_VALUE(CAST(val AS STRING), '$.temperature_c') AS DOUBLE) AS temperature_c,
  `$rowtime`                                                         AS received_at
FROM `iot-telemetry`
LIMIT 5;

-- PASSO 1: camada tratada (JSON parseado; instante da medição e da recepção separados)
CREATE TABLE iot_telemetry_parsed AS
SELECT
  JSON_VALUE(CAST(val AS STRING), '$.device_id')                     AS device_id,
  JSON_VALUE(CAST(val AS STRING), '$.timestamp')                     AS measured_at,
  CAST(JSON_VALUE(CAST(val AS STRING), '$.temperature_c') AS DOUBLE) AS temperature_c,
  CAST(JSON_VALUE(CAST(val AS STRING), '$.humidity_pct')  AS DOUBLE) AS humidity_pct,
  CAST(JSON_VALUE(CAST(val AS STRING), '$.battery_pct')   AS DOUBLE) AS battery_pct,
  JSON_VALUE(CAST(val AS STRING), '$.status')                        AS status,
  `$rowtime`                                                         AS received_at
FROM `iot-telemetry`;

-- PASSO 2: cache de ultimo valor por sensor (tabela upsert, chave = device_id)
CREATE TABLE iot_last_value (
  PRIMARY KEY (device_id) NOT ENFORCED
) WITH ('changelog.mode' = 'upsert') AS
SELECT device_id, measured_at, received_at, temperature_c, humidity_pct, battery_pct, status
FROM (
  SELECT COALESCE(device_id, 'unknown') AS device_id,
         measured_at, received_at, temperature_c, humidity_pct, battery_pct, status,
         ROW_NUMBER() OVER (PARTITION BY COALESCE(device_id, 'unknown') ORDER BY received_at DESC) AS rn
  FROM iot_telemetry_parsed
) WHERE rn = 1;

-- Consulta da demo:
-- SELECT * FROM iot_last_value;

-- LIMPEZA (rode antes de recriar; um por vez, nesta ordem: primeiro a tabela dependente):
-- DROP TABLE iot_last_value;
-- DROP TABLE iot_telemetry_parsed;

-- ALTERNATIVA ao PASSO 1+2 (um unico statement, deduplicando direto pelo $rowtime do mirror).
-- Use se o PASSO 2 der erro de ordenacao/time attribute:
-- CREATE TABLE iot_last_value (PRIMARY KEY (device_id) NOT ENFORCED) WITH ('changelog.mode'='upsert') AS
-- SELECT device_id, measured_at, received_at, temperature_c, humidity_pct, battery_pct, status
-- FROM (
--   SELECT
--     COALESCE(JSON_VALUE(CAST(val AS STRING), '$.device_id'), 'unknown') AS device_id,
--     JSON_VALUE(CAST(val AS STRING), '$.timestamp') AS measured_at,
--     CAST(JSON_VALUE(CAST(val AS STRING), '$.temperature_c') AS DOUBLE) AS temperature_c,
--     CAST(JSON_VALUE(CAST(val AS STRING), '$.humidity_pct')  AS DOUBLE) AS humidity_pct,
--     CAST(JSON_VALUE(CAST(val AS STRING), '$.battery_pct')   AS DOUBLE) AS battery_pct,
--     JSON_VALUE(CAST(val AS STRING), '$.status') AS status,
--     `$rowtime` AS received_at,
--     ROW_NUMBER() OVER (PARTITION BY JSON_VALUE(CAST(val AS STRING), '$.device_id') ORDER BY `$rowtime` DESC) AS rn
--   FROM `iot-telemetry`
-- ) WHERE rn = 1;
