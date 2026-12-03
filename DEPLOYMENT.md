# Production Deployment Guide

## Overview

This guide covers deploying the MFD Portfolio Dashboard API to production. The application is a FastAPI-based service with background job processing for TRI data fetching.

## Prerequisites

- Docker 24+ and Docker Compose 2.20+
- PostgreSQL 16+ (external or via docker-compose)
- Redis 7+ (for rate limiting and caching)
- SSL certificates (for HTTPS)
- Domain name with DNS configured

## Quick Start

### 1. Environment Configuration

Copy the example environment file and configure:

```bash
cp .env.example .env
# Edit .env with your production values
```

Required environment variables:

```bash
# Application
MFD_ENV=production
MFD_DEBUG=false
MFD_SECRET_KEY=<generate-with: openssl rand -base64 32>
MFD_API_KEY_PREFIX=mfd_
MFD_API_KEY_LENGTH=32

# Database (PostgreSQL)
MFD_DATABASE_URL=postgresql://user:password@db:5432/mfd
MFD_DB_POOL_SIZE=10
MFD_DB_MAX_OVERFLOW=20
MFD_DB_POOL_TIMEOUT=30
MFD_DB_POOL_RECYCLE=1800
MFD_DB_POOL_PRE_PING=true
MFD_DB_ECHO=false

# Redis
REDIS_URL=redis://redis:6379/0
REDIS_MAX_CONNECTIONS=20
REDIS_SOCKET_TIMEOUT=5
REDIS_SOCKET_CONNECT_TIMEOUT=5

# CORS
MFD_ALLOWED_ORIGINS=https://yourdomain.com,https://www.yourdomain.com
MFD_CORS_ALLOW_CREDENTIALS=false

# Rate Limiting
RATE_LIMIT_RPM=30
RATE_LIMIT_RPH=500
RATE_LIMIT_ADMIN_RPM=120
RATE_LIMIT_ADMIN_RPH=2000
REDIS_URL=redis://redis:6379/0

# Logging
LOG_LEVEL=INFO
LOG_FORMAT=json
LOG_INCLUDE_REQUEST_ID=true
LOG_INCLUDE_USER_ID=true
LOG_MASK_SENSITIVE=true
LOG_FILE=/app/logs/app.log
LOG_MAX_BYTES=10485760
LOG_BACKUP_COUNT=5

# File Upload
MAX_FILE_SIZE=26214400
UPLOAD_CHUNK_SIZE=1048576
ALLOWED_EXTENSIONS=.xlsx,.csv
UPLOAD_TEMP_DIR=/app/uploads

# Health Checks
HEALTH_DB_TIMEOUT=5
HEALTH_REDIS_TIMEOUT=3
HEALTH_LIVENESS_PATH=/healthz
HEALTH_READINESS_PATH=/readyz
HEALTH_STARTUP_PATH=/startupz

# Database
POSTGRES_USER=mfd_user
POSTGRES_PASSWORD=<secure-password>
POSTGRES_DB=mfd
```

### 2. Generate Secrets

```bash
# Generate secret key
openssl rand -base64 32

# Generate database password
openssl rand -base64 24
```

### 3. Deploy with Docker Compose

```bash
# Build and start services
docker-compose up -d --build

# Check status
docker-compose ps

# View logs
docker-compose logs -f api
```

### 4. Verify Deployment

```bash
# Health checks
curl https://yourdomain.com/healthz    # Liveness
curl https://yourdomain.com/readyz     # Readiness
curl https://yourdomain.com/startupz   # Startup

# API health (legacy)
curl https://yourdomain.com/api/v1/health
```

## Production Configuration

### Required Environment Variables

| Variable | Required | Description |
|----------|----------|-------------|
| `MFD_ENV` | Yes | `production` |
| `MFD_DEBUG` | Yes | `false` |
| `MFD_SECRET_KEY` | Yes | 32+ char secret for JWT/API keys |
| `MFD_DATABASE_URL` | Yes | PostgreSQL connection string |
| `REDIS_URL` | Yes | Redis connection string |
| `MFD_ALLOWED_ORIGINS` | Yes | Comma-separated allowed origins |
| `MFD_SECRET_KEY` | Yes | 32+ char base64 secret |
| `POSTGRES_PASSWORD` | Yes | Database password |
| `POSTGRES_USER` | Yes | Database user |
| `POSTGRES_DB` | Yes | Database name |

### Optional Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `MFD_DEBUG` | `false` | Enable debug mode (never in production) |
| `MFD_API_KEY_PREFIX` | `mfd_` | API key prefix |
| `MFD_API_KEY_LENGTH` | `32` | API key length |
| `MFD_DB_POOL_SIZE` | `10` | DB connection pool size |
| `MFD_DB_MAX_OVERFLOW` | `20` | Max overflow connections |
| `MFD_DB_POOL_TIMEOUT` | `30` | Pool timeout (seconds) |
| `MFD_DB_POOL_RECYCLE` | `1800` | Connection recycle (seconds) |
| `REDIS_MAX_CONNECTIONS` | `20` | Redis max connections |
| `RATE_LIMIT_RPM` | `30` | Requests per minute (viewer) |
| `RATE_LIMIT_ADMIN_RPM` | `120` | Admin requests per minute |
| `LOG_LEVEL` | `INFO` | Log level |
| `LOG_FORMAT` | `json` | Log format (json/text) |
| `LOG_FILE` | `/app/logs/app.log` | Log file path |
| `MAX_FILE_SIZE` | `26214400` | Max upload size (bytes) |
| `HEALTH_DB_TIMEOUT` | `5` | DB health timeout (seconds) |
| `HEALTH_REDIS_TIMEOUT` | `3` | Redis health timeout |

## Database Migrations

### Run Migrations

```bash
# Run migrations
docker-compose exec api python -m alembic upgrade head

# Or use the migration script
docker-compose exec api python -m mfd_dashboard.db.migrations upgrade
```

### Create Migration

```bash
docker-compose exec api python -m alembic revision --autogenerate -m "description"
```

### Database Commands

```bash
# Backup database
docker-compose exec db pg_dump -U $POSTGRES_USER $POSTGRES_DB > backup.sql

# Restore database
docker-compose exec -T db psql -U $POSTGRES_USER $POSTGRES_DB < backup.sql

# Connect to database
docker-compose exec db psql -U $POSTGRES_USER $POSTGRES_DB
```

## Health Checks

### Endpoints

| Endpoint | Purpose | Expected Response |
|----------|---------|-------------------|
| `/healthz` | Liveness | `200 OK` - app is running |
| `/readyz` | Readiness | `200 OK` - ready for traffic, `503` if not ready |
| `/startupz` | Startup | `200 OK` - startup complete |
| `/api/v1/health` | Legacy | Backward compatibility |

### Readiness Checks

The `/readyz` endpoint checks:
- Database connectivity and query latency
- Redis connectivity (if configured)
- Database connection pool status

Returns `503 Service Unavailable` if any critical dependency is unhealthy.

### Monitoring

```bash
# Check health
curl -f https://yourdomain.com/healthz

# Check readiness
curl -f https://yourdomain.com/readyz

# Check with details
curl https://yourdomain.com/readyz | jq .
```

## Logging

### Log Format

JSON format with structured fields:
```json
{
  "timestamp": "2024-01-15T10:30:00.123Z",
  "level": "INFO",
  "logger": "mfd_dashboard.api.routes",
  "message": "Request completed",
  "request_id": "abc123",
  "user_id": "123",
  "endpoint": "/api/v1/imports/preview",
  "method": "POST",
  "status_code": 200,
  "duration_ms": 1250.5
}
```

### Log Fields

| Field | Description |
|-------|-------------|
| `timestamp` | ISO 8601 UTC timestamp |
| `level` | Log level (DEBUG, INFO, WARNING, ERROR) |
| `logger` | Logger name |
| `message` | Log message |
| `request_id` | Request correlation ID |
| `user_id` | Authenticated user ID (masked) |
| `user_role` | User role (admin/viewer) |
| `endpoint` | API endpoint path |
| `method` | HTTP method |
| `status_code` | HTTP status code |
| `duration_ms` | Request duration in ms |
| `error_code` | Error code (if error) |
| `exception` | Stack trace (if error) |

### Masked Fields

The following are automatically masked in logs:
- API keys, tokens, secrets
- Email addresses
- Credit card numbers
- File paths
- SQL passwords
- Client identifiers (client_id, folio_number, iwell_code)
- Stack traces (file paths masked)

### Log Rotation

Configured via environment:
- `LOG_MAX_BYTES`: Max file size (default 10MB)
- `LOG_BACKUP_COUNT`: Number of backup files (default 5)
- `LOG_FORMAT`: `json` or `text` (default: json)

## Background Workers

### TRI Job Processor

The application includes a background worker for fetching TRI (Total Return Index) data from NSE.

### Worker Management

```bash
# Check worker status
curl https://yourdomain.com/api/v1/benchmarks/levels/refresh | jq .

# Manually trigger refresh
curl -X POST https://yourdomain.com/api/v1/benchmarks/levels/refresh \
  -H "X-API-Key: <admin-key>" \
  -H "Content-Type: application/json" \
  -d '{"years": 5}'

# Check job status
curl https://yourdomain.com/api/v1/benchmarks/levels/refresh/<job_id>

# Retry failed job
curl -X POST https://yourdomain.com/api/v1/benchmarks/levels/refresh/<job_id>/retry \
  -H "X-API-Key: <admin-key>"

# Cancel queued job
curl -X POST https://yourdomain.com/api/v1/benchmarks/levels/refresh/<job_id>/cancel \
  -H "X-API-Key: <admin-key>"

# Recover stale jobs
curl -X POST https://yourdomain.com/api/v1/benchmarks/levels/refresh/recover-stale \
  -H "X-API-Key: <admin-key>"
```

### Worker Configuration

| Variable | Default | Description |
|----------|---------|-------------|
| `POLL_INTERVAL_SECONDS` | `5` | Job polling interval |
| `LOCK_TTL_MINUTES` | `5` | Lock TTL |
| `HEARTBEAT_INTERVAL_SECONDS` | `60` | Heartbeat interval |
| `MAX_JOB_RUNTIME_MINUTES` | `30` | Job timeout |
| `MAX_RECOVERY_ATTEMPTS` | `3` | Max recovery attempts |

## Rate Limiting

### Configuration

| Endpoint | Viewer (RPM/RPH) | Admin (RPM/RPH) |
|----------|------------------|-----------------|
| `/imports/preview` | 10 / 100 | 30 / 300 |
| `/imports/{id}/confirm` | 10 / 50 | 30 / 150 |
| `/benchmarks/levels/refresh` | 5 / 20 | 15 / 60 |
| `/benchmarks/levels/refresh/{id}/retry` | 10 / 30 | 30 / 90 |
| `/benchmarks/levels/refresh/{id}/cancel` | 10 / 30 | 30 / 90 |
| `/benchmarks/levels/refresh/recover-stale` | 2 / 5 | 10 / 30 |

### Headers

Rate limit responses include:
- `X-RateLimit-Limit-Minute`
- `X-RateLimit-Remaining-Minute`
- `X-RateLimit-Limit-Hour`
- `X-RateLimit-Remaining-Hour`
- `Retry-After` (on 429)

### 429 Response

```json
{
  "detail": "Rate limit exceeded. Please slow down your requests.",
  "headers": {
    "X-RateLimit-Limit-Minute": "30",
    "X-RateLimit-Remaining-Minute": "0",
    "X-RateLimit-Limit-Hour": "2000",
    "X-RateLimit-Remaining-Hour": "0",
    "Retry-After": "45"
  }
}
```

## Reverse Proxy Configuration

### Nginx Configuration

```nginx
server {
    listen 80;
    server_name yourdomain.com;
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name yourdomain.com;

    ssl_certificate /etc/nginx/certs/fullchain.pem;
    ssl_certificate_key /etc/nginx/certs/privkey.pem;
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers HIGH:!aNULL:!MD5;

    # Security headers
    add_header X-Frame-Options "DENY";
    add_header X-Content-Type-Options "nosniff";
    add_header X-XSS-Protection "1; mode=block";
    add_header Referrer-Policy "strict-origin-when-cross-origin";
    add_header Content-Security-Policy "default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline';";

    # Proxy to API
    location /api/ {
        proxy_pass http://api:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_set_header X-Request-ID $request_id;
        proxy_read_timeout 60s;
        proxy_send_timeout 60s;
    }

    # Health checks (no auth required)
    location /healthz {
        proxy_pass http://api:8000;
        access_log off;
    }
    location /readyz {
        proxy_pass http://api:8000;
        access_log off;
    }
    location /startupz {
        proxy_pass http://api:8000;
        access_log off;
    }

    # Static files (if serving frontend)
    location / {
        root /usr/share/nginx/html;
        try_files $uri $uri/ /index.html;
    }
}
```

### Required Headers

The application expects these headers from the reverse proxy:
- `X-Forwarded-For` - Client IP
- `X-Forwarded-Proto` - Protocol (http/https)
- `X-Request-ID` - Request correlation ID (optional, generated if missing)

## Container Security

### Security Features

- Non-root user (`appuser`, UID 1000)
- Read-only root filesystem
- Dropped capabilities (`ALL` dropped, minimal added)
- No new privileges
- tmpfs for `/tmp` and `/var/run`
- Read-only root filesystem
- Secrets not baked into image

### Security Headers

Applied by reverse proxy:
- `X-Frame-Options: DENY`
- `X-Content-Type-Options: nosniff`
- `X-XSS-Protection: 1; mode=block`
- `Referrer-Policy: strict-origin-when-cross-origin`
- `Content-Security-Policy: default-src 'self'; ...`

### Secrets Management

- **Never** bake secrets into Docker image
- Use Docker secrets or environment variables
- Rotate secrets regularly
- Use external secret manager (Vault, AWS Secrets Manager) for production

```bash
# Docker secrets example
echo "your-secret" | docker secret create mfd_secret_key -
docker service create --secret mfd_secret_key ...
```

## Backup and Recovery

### Database Backup

```bash
# Automated backup (cron)
0 2 * * * docker-compose exec -T db pg_dump -U $POSTGRES_USER $POSTGRES_DB | gzip > /backups/mfd_$(date +\%F).sql.gz

# Retention (keep 30 days)
find /backups -name "mfd_*.sql.gz" -mtime +30 -delete
```

### Recovery

```bash
# Stop application
docker-compose stop api

# Restore database
docker-compose exec -T db psql -U $POSTGRES_USER $POSTGRES_DB < backup.sql

# Start application
docker-compose start api
```

## Scaling

### Horizontal Scaling

```yaml
# docker-compose.yml
services:
  api:
    deploy:
      replicas: 3
      resources:
        limits:
          cpus: '2'
          memory: 2G
```

### Load Balancing

Use nginx or cloud load balancer with:
- Health checks on `/healthz`
- Sticky sessions not required (stateless API)
- Rate limiting at load balancer level (optional)

### Redis Scaling

For high traffic, use Redis Cluster:
```yaml
redis:
  image: redis:7-alpine
  command: redis-server --cluster-enabled yes --cluster-config-file nodes.conf
  # ... cluster configuration
```

## Monitoring

### Metrics to Monitor

| Metric | Alert Threshold |
|--------|-----------------|
| API latency (p95) | > 2s |
| Error rate | > 1% |
| Database connections | > 80% of pool |
| Redis memory | > 80% maxmemory |
| Disk usage | > 80% |
| Background job queue | > 100 pending |

### Prometheus Metrics (Optional)

Add `prometheus-fastapi-instrumentator` for `/metrics` endpoint.

```python
from prometheus_fastapi_instrumentator import Instrumentator
Instrumentator().instrument(app).expose(app)
```

## Troubleshooting

### Common Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| 503 on `/readyz` | DB/Redis down | Check dependencies |
| 429 Too Many Requests | Rate limit exceeded | Increase limits or optimize |
| 500 Internal Error | Unhandled exception | Check logs |
| Slow imports | Large files | Increase timeouts |
| Redis connection failed | Redis down | Check Redis health |
| Database locked | SQLite contention | Use PostgreSQL |

### Debug Commands

```bash
# View API logs
docker-compose logs -f api --tail=100

# Check database
docker-compose exec db psql -U mfd_user -c "SELECT * FROM upload_batches ORDER BY created_at DESC LIMIT 5;"

# Check Redis
docker-compose exec redis redis-cli INFO

# Check rate limits
curl -I https://yourdomain.com/api/v1/imports/preview

# View application logs
docker-compose logs -f api | jq .
```

## Security Checklist

- [ ] `MFD_DEBUG=false`
- [ ] `MFD_SECRET_KEY` is 32+ chars, randomly generated
- [ ] `MFD_DATABASE_URL` uses PostgreSQL with SSL
- [ ] `REDIS_URL` uses password if external
- [ ] `MFD_ALLOWED_ORIGINS` restricted to production domains
- [ ] `MFD_CORS_ALLOW_CREDENTIALS=false`
- [ ] `MFD_DEBUG=false`
- [ ] SSL/TLS certificates valid
- [ ] Security headers configured in nginx
- [ ] Database passwords rotated
- [ ] API keys rotated
- [ ] Logs shipped to secure storage
- [ ] Backups tested
- [ ] Monitoring alerts configured

## Rollback Procedure

```bash
# Rollback to previous version
docker-compose pull api:previous-tag
docker-compose up -d api

# Verify
curl https://yourdomain.com/healthz
curl https://yourdomain.com/readyz

# If issues, rollback database
docker-compose exec -T db psql -U $POSTGRES_USER $POSTGRES_DB < backup_before_deploy.sql
```

## Support

For deployment issues:
1. Check logs: `docker-compose logs -f api`
2. Verify health: `curl https://yourdomain.com/readyz`
3. Check dependencies: `docker-compose ps`
4. Review configuration: `docker-compose config`

---

*Last updated: 2024-01-15*
*Version: 1.0*