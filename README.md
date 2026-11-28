# AI News Automation Workflow (n8n + Gemini)

An importable **n8n (v1.x+)** workflow that fetches AI & tech RSS feeds on a daily schedule, deduplicates previously processed items, summarizes new articles with **Google Gemini**, validates the summary output, and sends a digest via **Gmail** (with optional dry-run mode and failure alerting).

---

## Workflow Architecture

```text
Schedule Trigger (10:00 daily)
   ├── RSS Read (AI Business: https://aibusiness.com/rss.xml)
   └── RSS Read (TechCrunch: https://techcrunch.com/feed/)
           ↓
       Merge Feeds
           ↓
Deduplicate & Normalize Items ($getWorkflowStaticData)
           ↓
   Aggregate New Articles
           ↓
Summarize with Gemini (Google Gemini Chat Model)
           ↓
  Validate Summary Output
           ↓
IF Live Delivery ($env.DRY_RUN !== 'true')
   ├── true  → Send Digest (Gmail)
   └── false → Dry Run Output Only

Error Trigger → Send Failure Alert (Gmail)
```

---

## Quick Start (Import into n8n)

1. Open your **n8n** instance (tested for **n8n v1.x+** using `executionOrder: "v1"`).
2. Import [`ai-news-digest-workflow.json`](ai-news-digest-workflow.json).
3. Configure credentials inside n8n (placeholder IDs are used in the repo export):
   - **Google Gemini (`googlePalmApi`)** on `Google Gemini Chat Model`
   - **Gmail OAuth2 (`gmailOAuth2`)** on `Send Digest (Gmail)` and `Send Failure Alert (Gmail)`
4. Set environment variables in n8n:
   - `DIGEST_RECIPIENT_EMAIL` — target email address for daily digests
   - `ALERT_EMAIL` *(optional)* — recipient for workflow error notifications (defaults to `DIGEST_RECIPIENT_EMAIL`)
   - `DRY_RUN=true` *(optional)* — validates RSS + Gemini summarization without sending Gmail messages
5. Run a manual execution with `DRY_RUN=true`, inspect the output (see [`example-digest.md`](example-digest.md)), then activate the workflow.

---

## Reliability & Security Notes

- **Sanitized Export:** Personal email addresses, webhook IDs, instance IDs, and account credential IDs have been removed from the workflow JSON.
- **Persistent Deduplication:** `Deduplicate & Normalize Items` stores the last 500 seen article GUIDs/links in n8n workflow static data (`$getWorkflowStaticData('global')`) so repeated runs do not re-send old items.
- **Output Validation & Alerts:** Empty/invalid Gemini summaries fail fast and trigger the `Error Trigger` failure notification path.

---

## Validation

Run the workflow JSON and sanitization tests locally:

```bash
python -m unittest discover -s tests -v
```
