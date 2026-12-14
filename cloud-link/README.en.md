# Cluster Linking: on-prem (CP) -> Confluent Cloud Dedicated (Azure)
Source cluster ID: SOURCE_CLUSTER_ID

1) Cloud (`confluent` CLI): create the INBOUND link
   confluent kafka link create onprem-to-cloud \
     --source-cluster SOURCE_CLUSTER_ID \
     --config-file cloud-link/dest-link.config \
     --environment env-XXXXXX --cluster lkc-XXXXXX

2) On-prem: create the OUTBOUND link (--cluster-id = cloud cluster ID, lkc-XXXXXX).
   First copy source-link.config.example to source-link.config and fill in your API key/secret.
   docker cp cloud-link/source-link.config broker:/tmp/
   docker exec broker kafka-cluster-links --bootstrap-server broker:29092 --create \
     --link onprem-to-cloud --config-file /tmp/source-link.config --cluster-id lkc-XXXXXX

3) Cloud: create the mirror topics
   confluent kafka mirror create iot-telemetry   --link onprem-to-cloud --environment env-XXXXXX --cluster lkc-XXXXXX
   confluent kafka mirror create iot-telemetry-2 --link onprem-to-cloud --environment env-XXXXXX --cluster lkc-XXXXXX
