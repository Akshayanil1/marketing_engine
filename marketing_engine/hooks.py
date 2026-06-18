app_name = "marketing_engine"
app_title = "Marketing Engine"
app_publisher = "Akshayanil"
app_description = "Headless Marketing & SEO Automation Engine"
app_email = "akshayanil@example.com"
app_license = "MIT"

# --------------------------------------------------------------------------
# Includes
# --------------------------------------------------------------------------

app_include_css = None
app_include_js = None

# --------------------------------------------------------------------------
# Doc Events
# --------------------------------------------------------------------------

doc_events = {
    "Sales Invoice": {
        "on_submit": "marketing_engine.roi_attribution.utils.mark_invoice_attribution",
        "on_cancel": "marketing_engine.roi_attribution.utils.unmark_invoice_attribution",
    },
    "Quotation": {
        "on_submit": "marketing_engine.roi_attribution.utils.mark_quotation_attribution",
    },
}

# --------------------------------------------------------------------------
# Scheduled Tasks
# --------------------------------------------------------------------------

scheduler_events = {
    "daily": [
        "marketing_engine.meta_ads.tasks.sync_all_campaigns",
        "marketing_engine.meta_ads.tasks.process_lead_webhooks",
    ],
    "weekly": [
        "marketing_engine.seo_tracker.tasks.fetch_all_rankings",
    ],
    "hourly": [
        "marketing_engine.roi_attribution.tasks.refresh_attribution_cache",
    ],
}

# --------------------------------------------------------------------------
# Webhooks
# --------------------------------------------------------------------------

webhook_hooks = {
    "meta_lead_form": {
        "request": {
            "method": "POST",
            "endpoint": "/api/method/marketing_engine.meta_ads.api.meta_lead_webhook",
        },
        "headers": {
            "Content-Type": "application/json",
        },
    },
}

# --------------------------------------------------------------------------
# Fixtures (for custom fields / property setters)
# --------------------------------------------------------------------------

fixtures = [
    {
        "dt": "Custom Field",
        "filters": [["module", "in", ["Marketing Engine", "Meta Ads", "SEO Tracker", "ROI & Attribution"]]],
    },
]

# --------------------------------------------------------------------------
# Override DocType Class
# --------------------------------------------------------------------------

override_doctype_class = {
    "Sales Invoice": "marketing_engine.roi_attribution.overrides.SalesInvoiceOverride",
}

# --------------------------------------------------------------------------
# Jinja
# --------------------------------------------------------------------------

jinja = {
    "methods": [
        "marketing_engine.roi_attribution.utils.get_roas_for_invoice",
    ],
}

# --------------------------------------------------------------------------
# Permissions
# --------------------------------------------------------------------------

# Add custom permissions via hooks if needed
