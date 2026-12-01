# Signed alert workflow

The workflow receives C4 webhooks, checks HMAC-SHA256 over the raw request body,
and routes valid critical and warning alerts to a Slack channel. Invalid signatures
receive HTTP 401. The workflow is shipped inactive and its Slack nodes require a
Slack credential to be selected in n8n. No credential or webhook URL is bundled.

## Local setup

1. Install and start Docker Desktop. Set `CS_WEBHOOK_SECRET` and
   `CS_ALERT_SLACK_CHANNEL` in your shell, using a test Slack channel ID.
2. From the repository root run
   `docker compose -f integrations/n8n/docker-compose.n8n.yml up -d`.
   Open `http://localhost:5678` and complete n8n's first-run setup.
3. Import `cloudsentinel-alerts.workflow.json`. Connect a Slack credential to
   both Slack nodes, verify their channel selection, then publish the workflow.
4. In the application's local `.env`, set `CS_ALERTS_ENABLED=true`,
   `CS_WEBHOOK_URL` to the n8n production webhook URL and `CS_WEBHOOK_SECRET`
   to the same secret. Run `python -m integrations.alerts.demo`. Check Slack
   and n8n execution history for the synthetic alert.

The n8n service binds to localhost. The Code node reads the shared secret from
the container environment and requires the built-in `crypto` module. The compose
file enables environment access for workflow nodes. Use this configuration only
for a trusted local development instance. If task runners are moved to a
separate container, pass the necessary settings and secret to that runner too.

## Publish local environment to the internet

For a short development test, run `cloudflared tunnel --url http://localhost:5678`
and set the application's `CS_WEBHOOK_URL` to the resulting HTTPS address plus
`/webhook/cloudsentinel`. The tunnel exposes the local n8n service, including its
UI, to the internet. n8n authentication and the webhook HMAC protect their
respective routes. Stop the tunnel when testing is complete.

The exported workflow imported successfully into the pinned n8n version in an
isolated local container. Invalid signatures returned 401. A valid synthetic
request returned 200 when the Slack nodes were replaced with no-ops in that test.
The sender retries one timeout or 5xx response. A timeout after Slack receives a
message can produce a duplicate. Queue processing finishes without guaranteeing
Slack delivery; inspect n8n and Slack to confirm it. The sample workflow and
live Slack/tunnel delivery require validation in the target n8n environment.
