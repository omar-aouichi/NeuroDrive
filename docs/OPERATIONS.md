# Operations Guide

## Core local stack

```bash
sudo docker compose up -d --build
sudo docker compose exec backend python -m app.seed
```

## Expanded platform stack

```bash
sudo docker compose --profile platform up -d --build
```

This starts Redis, RabbitMQ, Celery, Elasticsearch, MinIO, Prometheus, Grafana, and Loki alongside the app.

## DBeaver

Connect to PostgreSQL with:

```text
Host: localhost
Port: 15432
Database: neurodrive
Username: neurodrive
Password: neurodrive
```

## Backups

```bash
sudo docker compose exec db pg_dump -U neurodrive neurodrive > backups/neurodrive.sql
```

## Kubernetes

```bash
kubectl apply -f k8s/neurodrive.yaml
```

Replace image names and secrets before applying to a real cluster.
