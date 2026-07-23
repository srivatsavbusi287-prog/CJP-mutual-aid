# Free-Tier Deployment

This configuration is suitable for a demo or small civic pilot that accepts the
availability and recovery limitations of free hosting. Render free services
sleep when idle and Render does not recommend free instances for production.
Neon Free has limited storage and restore history. Confirm that Vercel Hobby
terms fit the project's organizational use before launch.

## 1. Create the Git Repository

This directory must be pushed to a Git provider before Render or Vercel can
deploy it:

```bash
git init
git add .
git commit -m "Prepare CJP platform for cloud deployment"
git branch -M main
git remote add origin <repository-url>
git push -u origin main
```

Do not commit `.env` files, database files, or generated secrets.

## 2. Create Neon PostgreSQL

1. Create a Neon project using PostgreSQL 17.
2. Select the region nearest the Render service.
3. Copy the pooled connection string with TLS enabled.
4. Store it only as Render's `DATABASE_URL`.

The backend converts standard `postgresql://` URLs to the psycopg SQLAlchemy
dialect automatically. The Render start command applies Alembic migrations
before starting the API.

## 3. Generate Secrets

Generate independent encryption and coordinator credentials:

```bash
python3 -c "import base64,secrets; print(base64.urlsafe_b64encode(secrets.token_bytes(32)).decode())"
python3 -c "import secrets; print(secrets.token_urlsafe(48))"
```

Use the first value for `PII_ENCRYPTION_KEY` and the second for
`COORDINATOR_API_KEY`. Losing the encryption key makes stored private data
unrecoverable. Store both in a password manager and restrict coordinator access.

## 4. Deploy Render

Create a Render Blueprint from the repository's `render.yaml`. Supply these
secret values when prompted:

| Variable | Value |
| --- | --- |
| `DATABASE_URL` | Neon pooled PostgreSQL URL |
| `ALLOWED_ORIGINS` | Exact Vercel production URL, with no trailing slash |
| `ALLOWED_ORIGIN_REGEX` | Optional constrained preview-domain regex |
| `COORDINATOR_API_KEY` | Generated coordinator secret |
| `PII_ENCRYPTION_KEY` | Generated 32-byte base64 key |
| `SMTP_HOST` | SMTP provider hostname |
| `SMTP_PORT` | SMTP provider port, normally `587` |
| `SMTP_USERNAME` | SMTP provider username |
| `SMTP_PASSWORD` | SMTP provider password or API credential |
| `SMTP_FROM_EMAIL` | Verified sender address |

`ENVIRONMENT=production` prevents startup with SQLite, weak/missing secrets,
missing mail delivery settings, or no HTTPS CORS origin. The default SMTP mode
uses STARTTLS on port 587. Do not set `allow_credentials` unless cookie-based
authentication is implemented.

After deployment, verify:

```bash
curl https://<render-host>/api/v1/health
curl https://<render-host>/api/v1/ready
```

`health` is the Render liveness endpoint. `ready` verifies the Neon connection.

## 5. Deploy Vercel

1. Import the same repository into Vercel.
2. Set the Root Directory to `frontend`.
3. Set `NEXT_PUBLIC_API_URL` for Production and Preview to
   `https://<render-host>/api/v1`.
4. Deploy using Node.js 22.
5. If the final Vercel domain differs from `ALLOWED_ORIGINS`, update Render and
   redeploy the backend.

`NEXT_PUBLIC_API_URL` is public and build-time inlined. Changing it requires a
new frontend deployment.

## 6. End-to-End Verification

1. Submit a request through `/request-help`.
2. Save its tracking code.
3. Restart or redeploy the Render service.
4. Retrieve the record through `/api/v1/admin/intakes` with the coordinator
   bearer token to prove database persistence.
5. Submit the same payload twice with one `Idempotency-Key`; verify both
   responses return the same tracking code.
6. Publish the intake through the coordinator API, submit a helper offer, and
   verify the requester receives exactly one email containing the helper's
   email address.
7. Test an allowed CORS preflight:

```bash
curl -i -X OPTIONS https://<render-host>/api/v1/intake \
  -H 'Origin: https://<vercel-host>' \
  -H 'Access-Control-Request-Method: POST' \
  -H 'Access-Control-Request-Headers: content-type,idempotency-key'
```

The response must include the exact Vercel origin in
`Access-Control-Allow-Origin`.

## Go-Live Controls

- Export and test a Neon restore before collecting real private data.
- Assign ownership for the coordinator credential and rotate it on staff change.
- Retain the PII encryption key separately from Render and Neon.
- Establish a daily coordinator intake-review routine.
- Publish privacy, retention, incident, and contact policies.
- Add a managed OIDC/passkey provider before multiple coordinators need access.
- Upgrade away from free compute before promising availability or response-time
  guarantees.
- Do not use synthetic uptime pings as a substitute for an availability plan.
