# S3 client

A tool that speaks the S3 protocol. It has its own pair of S3 keys instead of an API key.

- Where: Clients
- Proof: supabase/docker/docker-compose.yml:418-419@e62ad28740

## Sends

- `/storage/v1/s3` (s3) to [api-gw](api-gw.md), live. Lists, uploads and downloads with S3 signatures.
  - Proof: `supabase/docker/tests/test-s3.sh:27@e62ad28740`, `supabase/docker/volumes/api/envoy/lds.template.yaml:452-455@e62ad28740`
