# CJP Mutual-Aid Platform

Next.js and FastAPI implementation of the CJP mutual-aid platform described in
[the product blueprint](./2026-07-22-cjp-mutual-aid-platform-design.md).

## Current Capabilities

- Live public needs and impact data served through FastAPI
- Encrypted, durable request-help and help-offer submissions
- PostgreSQL in production and SQLite for local development
- Alembic database migrations
- Idempotent submission receipts and per-IP submission limits
- Privacy-preserving 5 km service-area checks with a manual-review fallback
- Ninety-day private-data retention with opportunistic expiry cleanup
- Bearer-protected coordinator intake and offer APIs
- Requester email notifications when a helper responds to a published need
- Optional encrypted requester and helper Instagram IDs for direct coordination
- Durable encrypted email outbox with coordinator-triggered retry
- Exact-origin CORS, request-size limits, and security headers
- Backend API tests, frontend lint/type checks, and GitHub Actions CI

The coordinator API key is a deployment baseline, not a replacement for the
OIDC/passkey staff identity system specified in the full product blueprint.

## Local Development

Required tools:

- Python 3.12
- Node.js 22
- npm

Install, migrate, and run both applications:

```bash
make install
make migrate
make dev
```

The frontend is available at `http://localhost:3000`; the API and development
OpenAPI UI are at `http://127.0.0.1:8000` and
`http://127.0.0.1:8000/docs`.

Local defaults use `backend/cjp_dev.db`. To use custom secrets or PostgreSQL,
copy values from `backend/.env.example` into `backend/.env`. Never commit
`.env` files.

The request form can perform a one-time browser location check against a
configurable 5 km service area. The server stores only `inside`, `outside`, or
`uncertain`, an accuracy band, reason code, check time, and policy version.
Exact coordinates are never written to the database or returned to
coordinators. Denied, unavailable, or imprecise readings go to manual review
and are not treated as fraud.

Helper notifications use SMTP configured through `SMTP_HOST`, `SMTP_PORT`,
`SMTP_USERNAME`, `SMTP_PASSWORD`, and `SMTP_FROM_EMAIL`. A requester receives
the helper's name, email, Instagram ID, support choice, and message only after
a coordinator publishes the linked intake. The email also identifies the
requester's submitted Instagram ID so both handles are clear. Email addresses
and Instagram IDs remain encrypted, never appear on public cards, and are never
returned to the helper. Failed deliveries do not discard the offer and can be
retried through `POST /api/v1/admin/notifications/retry`.

The default center uses the published Jantar Mantar landmark coordinates and
is deliberately marked provisional. Before deployment, set
`SERVICE_AREA_CENTER_LATITUDE`, `SERVICE_AREA_CENTER_LONGITUDE`, and
`SERVICE_AREA_POLICY_VERSION` to CJP's field-verified response point.

## Verification

Run the complete local check:

```bash
make check
```

Useful API checks:

```bash
curl http://127.0.0.1:8000/api/v1/health
curl http://127.0.0.1:8000/api/v1/ready
curl -i -X OPTIONS http://127.0.0.1:8000/api/v1/intake \
  -H 'Origin: http://localhost:3000' \
  -H 'Access-Control-Request-Method: POST' \
  -H 'Access-Control-Request-Headers: content-type,idempotency-key'
```

Coordinator records require a bearer token:

```bash
curl http://127.0.0.1:8000/api/v1/admin/intakes \
  -H "Authorization: Bearer $COORDINATOR_API_KEY"
```

## Deployment

The repository includes `render.yaml` for the backend and `frontend/vercel.json`
for the frontend. Follow [DEPLOYMENT.md](./DEPLOYMENT.md) for Neon, Render,
Vercel, secret generation, migration, CORS, and go-live verification.
