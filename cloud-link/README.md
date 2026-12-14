# Cluster Linking: on-prem (CP) -> Confluent Cloud Dedicated (Azure)
Source cluster ID: SOURCE_CLUSTER_ID

1) Cloud (CLI `confluent`): criar o link INBOUND
   confluent kafka link create onprem-to-cloud \
     --source-cluster SOURCE_CLUSTER_ID \
     --config-file cloud-link/dest-link.config \
     --environment env-XXXXXX --cluster lkc-XXXXXX

2) On-prem: copie source-link.config.example para source-link.config e preencha API key/secret. Depois crie o link OUTBOUND (--cluster-id = ID do cluster cloud, lkc-XXXXXX)
   docker cp cloud-link/source-link.config broker:/tmp/
   docker exec broker kafka-cluster-links --bootstrap-server broker:29092 --create \
     --link onprem-to-cloud --config-file /tmp/source-link.config --cluster-id lkc-XXXXXX

3) Cloud: criar os mirror topics
   confluent kafka mirror create iot-telemetry   --link onprem-to-cloud --environment env-XXXXXX --cluster lkc-XXXXXX
   confluent kafka mirror create iot-telemetry-2 --link onprem-to-cloud --environment env-XXXXXX --cluster lkc-XXXXXX
