import frappe
from frappe import _
import json
import hashlib
import hmac


@frappe.whitelist()
def meta_lead_webhook():
    payload = frappe.request.get_json(force=True)

    if not payload:
        frappe.throw(_("Empty payload"), frappe.ValidationError)

    entry = payload.get("entry", [{}])[0]
    changes = entry.get("changes", [{}])[0]
    value = changes.get("value", {})
    form_data = value.get("raw_lead_form_data", {})

    lead_id = form_data.get("lead_id") or value.get("lead_id")
    if not lead_id:
        frappe.throw(_("Missing lead_id in payload"), frappe.ValidationError)

    existing = frappe.db.exists("Meta Ads Lead Webhook", {"lead_id": lead_id})
    if existing:
        frappe.get_doc("Meta Ads Lead Webhook", existing)
        return {"status": "duplicate", "lead_id": lead_id}

    campaign_id = None
    ad_id = entry.get("id")
    if ad_id:
        campaign_id = frappe.db.get_value(
            "Meta Ads Campaign", {"campaign_id": {"like": f"%{ad_id}%"}}, "name"
        )

    lead_doc = frappe.get_doc({
        "doctype": "Meta Ads Lead Webhook",
        "lead_id": lead_id,
        "campaign": campaign_id,
        "full_name": _extract_name(form_data),
        "email": form_data.get("email", [{}])[0].get("value") if isinstance(form_data.get("email"), list) else form_data.get("email"),
        "phone": form_data.get("phone_number", [{}])[0].get("value") if isinstance(form_data.get("phone_number"), list) else form_data.get("phone_number"),
        "form_data": json.dumps(form_data, indent=2),
        "status": "Pending",
    })
    lead_doc.insert(ignore_permissions=True)
    frappe.db.commit()

    frappe.enqueue(
        "marketing_engine.meta_ads.tasks.process_single_lead",
        lead_webhook_name=lead_doc.name,
        queue="short",
        timeout=300,
    )

    return {"status": "received", "lead_id": lead_id, "docname": lead_doc.name}


@frappe.whitelist()
def sync_campaign_data(campaign_name):
    doc = frappe.get_doc("Meta Ads Campaign", campaign_name)
    if not doc.ad_account_id:
        frappe.throw(_("Ad Account ID is required"))

    from marketing_engine.meta_ads.connector import MetaAdsConnector
    connector = MetaAdsConnector()

    result = connector.get_campaign_insights(
        campaign_id=doc.campaign_id,
        ad_account_id=doc.ad_account_id,
    )

    if result.get("error"):
        frappe.throw(_(result["error"]))

    _update_campaign_stats(doc, result)
    _create_daily_sync(doc, result)

    return {"status": "synced", "campaign": campaign_name, "data": result}


def _extract_name(form_data):
    if isinstance(form_data.get("full_name"), list):
        return form_data["full_name"][0].get("value", "Unknown")
    return form_data.get("full_name", "Unknown")


def _update_campaign_stats(doc, data):
    doc.total_spend = data.get("spend", 0)
    doc.total_impressions = data.get("impressions", 0)
    doc.total_clicks = data.get("clicks", 0)
    doc.total_leads = data.get("leads", 0)
    doc.avg_ctr = data.get("ctr", 0)
    doc.avg_cpc = data.get("cpc", 0)
    doc.objective = data.get("objective", "")
    doc.last_synced = frappe.utils.now_datetime()
    doc.save(ignore_permissions=True)
    frappe.db.commit()


def _create_daily_sync(doc, data):
    today = frappe.utils.today()

    existing = frappe.db.exists(
        "Meta Ads Daily Sync",
        {"campaign": doc.name, "sync_date": today},
    )

    if existing:
        sync_doc = frappe.get_doc("Meta Ads Daily Sync", existing)
        sync_doc.spend = data.get("spend", 0)
        sync_doc.impressions = data.get("impressions", 0)
        sync_doc.clicks = data.get("clicks", 0)
        sync_doc.leads = data.get("leads", 0)
        sync_doc.reach = data.get("reach", 0)
        sync_doc.cost_per_lead = round(data.get("spend", 0) / data.get("leads", 1), 2) if data.get("leads") else 0
        sync_doc.save(ignore_permissions=True)
    else:
        leads = data.get("leads", 0)
        spend = data.get("spend", 0)
        frappe.get_doc({
            "doctype": "Meta Ads Daily Sync",
            "campaign": doc.name,
            "sync_date": today,
            "spend": spend,
            "impressions": data.get("impressions", 0),
            "clicks": data.get("clicks", 0),
            "leads": leads,
            "reach": data.get("reach", 0),
            "cost_per_lead": round(spend / leads, 2) if leads else 0,
        }).insert(ignore_permissions=True)

    frappe.db.commit()
