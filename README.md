# Marketing Engine

Headless Marketing & SEO Automation Engine for Frappe/ERPNext. A backend-focused app that acts as a central command center for digital marketing data using Frappe's standard Desk UI, background workers, and API webhooks.

## Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                        Frappe Bench                                 │
│                                                                     │
│  ┌──────────────────┐  ┌──────────────────┐  ┌──────────────────┐  │
│  │    Meta Ads      │  │   SEO Tracker    │  │  ROI & Attribution│  │
│  │    Module        │  │    Module        │  │     Module        │  │
│  └────────┬─────────┘  └────────┬─────────┘  └────────┬─────────┘  │
│           │                     │                      │            │
│           ▼                     ▼                      ▼            │
│  ┌──────────────────┐  ┌──────────────────┐  ┌──────────────────┐  │
│  │  Background Jobs │  │  Weekly Scripts  │  │  Server Scripts  │  │
│  │  (Daily Sync)    │  │  (Rank Check)    │  │  (Attribution)   │  │
│  └────────┬─────────┘  └────────┬─────────┘  └────────┬─────────┘  │
│           │                     │                      │            │
│           ▼                     ▼                      ▼            │
│  ┌─────────────────────────────────────────────────────────────┐    │
│  │                      MariaDB / MySQL                         │    │
│  └─────────────────────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────────────────┘
         │                     │                      │
         ▼                     ▼                      ▼
  ┌──────────────┐    ┌──────────────┐      ┌──────────────┐
  │ Meta Graph   │    │ Google SERP  │      │ ERPNext      │
  │ API          │    │ (Scraping)   │      │ Sales Invoices│
  └──────────────┘    └──────────────┘      └──────────────┘
```

## Modules

### 1. Meta Ads API Sync

| Component | Description |
|-----------|-------------|
| `Meta Ads Campaign` | DocType storing campaign metadata and aggregated stats |
| `Meta Ads Daily Sync` | Daily metrics: spend, impressions, clicks, leads, CTR, CPC |
| `Meta Ads Lead Webhook` | Catches Meta lead form submissions via webhook |
| **Background Job** | Daily scheduler pulls campaign insights from Meta Graph API |
| **Webhook** | Auto-converts Meta leads into ERPNext Lead DocTypes |

### 2. SEO Rank Tracker

| Component | Description |
|-----------|-------------|
| `SEO Keyword` | DocType for target keywords with current/previous/best position |
| `SEO Rank History Item` | Child table logging weekly position snapshots |
| **Weekly Script** | Fetches Google SERP rankings with position change calculation |
| **Report** | SEO Rank Tracker report with avg position, top-10 count |

### 3. ROI & Attribution

| Component | Description |
|-----------|-------------|
| `Marketing Campaign` | Master DocType tracking spend, revenue, ROAS, CPL, CPA |
| `Marketing Attribution Report` | Period-based attribution snapshots |
| **Server Script** | Auto-tags Sales Invoices with campaign source |
| **Report** | ROI Attribution report with ROAS, profitability analysis |

## Installation

### Prerequisites

- Frappe Bench installed ([guide](https://frappeframework.com/docs/user/en/bench))
- MariaDB or MySQL
- Redis

### Install the App

```bash
# From your bench directory
bench get-app https://github.com/Akshayanil1/marketing_engine
bench --site your-site.local install-app marketing_engine
bench --site your-site.local migrate
bench build
bench restart
```

### Configure Meta Ads API

Add to your site's `site_config.json`:

```json
{
    "meta_ads_access_token": "your_meta_graph_api_access_token"
}
```

Or set via bench:

```bash
bench --site your-site.local set-config meta_ads_access_token "your_token_here"
```

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/method/marketing_engine.meta_ads.api.meta_lead_webhook` | Meta lead form webhook |
| `POST` | `/api/method/marketing_engine.meta_ads.api.sync_campaign_data` | Manually trigger campaign sync |
| `POST` | `/api/method/marketing_engine.seo_tracker.tasks.fetch_all_rankings` | Manually trigger rank checks |

## Background Jobs

| Schedule | Function | Description |
|----------|----------|-------------|
| Daily | `meta_ads.tasks.sync_all_campaigns` | Sync all active campaign metrics |
| Daily | `meta_ads.tasks.process_lead_webhooks` | Process pending lead webhooks |
| Weekly | `seo_tracker.tasks.fetch_all_rankings` | Check keyword rankings |
| Hourly | `roi_attribution.tasks.refresh_attribution_cache` | Recalculate ROAS for all campaigns |

## Desk UI

After installation, find these under the **Marketing Engine** workspace:

- **Meta Ads** > Campaigns, Daily Sync, Lead Webhooks
- **SEO Tracker** > Keywords, Rank History
- **ROI & Attribution** > Campaigns, Attribution Reports
- **Reports**: Meta Ads Performance, SEO Rank Tracker, ROI Attribution

## Development

```bash
# Run tests
bench --site your-site.local run-tests --app marketing_engine

# Create new DocType
bench --site your-site.local console
>>> frappe.get_doc({"doctype": "Meta Ads Campaign", ...}).insert()
```

## License

MIT
