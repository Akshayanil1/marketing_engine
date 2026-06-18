import frappe
from frappe import _


def sync_all_campaigns():
    campaigns = frappe.get_all(
        "Meta Ads Campaign",
        filters={"status": "Active"},
        fields=["name"],
    )

    for campaign in campaigns:
        try:
            _sync_campaign_safe(campaign.name)
        except Exception as e:
            frappe.log_error(
                f"Failed to sync campaign {campaign.name}: {e}",
                "Meta Ads Daily Sync",
            )

    frappe.msgprint(
        _("Daily Meta Ads sync completed for {0} campaign(s)").format(len(campaigns)),
        alert=True,
    )


def _sync_campaign_safe(campaign_name):
    from marketing_engine.meta_ads.api import sync_campaign_data
    sync_campaign_data(campaign_name)


def sync_single_campaign(campaign_name):
    frappe.enqueue(
        "marketing_engine.meta_ads.api.sync_campaign_data",
        campaign_name=campaign_name,
        queue="default",
        timeout=300,
    )
    return f"Queued sync for {campaign_name}"


def process_lead_webhooks():
    pending = frappe.get_all(
        "Meta Ads Lead Webhook",
        filters={"status": "Pending"},
        fields=["name"],
        limit_page_length=50,
    )

    for lead in pending:
        try:
            process_single_lead(lead.name)
        except Exception as e:
            frappe.log_error(
                f"Failed to process lead {lead.name}: {e}",
                "Lead Webhook Processing",
            )
            frappe.db.set_value("Meta Ads Lead Webhook", lead.name, {
                "status": "Failed",
                "error_message": str(e),
            })


def process_single_lead(lead_webhook_name):
    doc = frappe.get_doc("Meta Ads Lead Webhook", lead_webhook_name)

    if doc.status != "Pending":
        return

    if doc.email and frappe.db.exists("Lead", {"email_id": doc.email}):
        doc.status = "Duplicate"
        doc.processed_on = frappe.utils.now_datetime()
        doc.save(ignore_permissions=True)
        frappe.db.commit()
        return

    lead = frappe.get_doc({
        "doctype": "Lead",
        "lead_name": doc.full_name or "Unknown Lead",
        "email_id": doc.email,
        "phone": doc.phone,
        "source": "Meta Ads",
        "campaign_name": doc.campaign,
    })
    lead.insert(ignore_permissions=True)

    if doc.campaign:
        campaign_doc = frappe.get_doc("Meta Ads Campaign", doc.campaign)
        campaign_doc.total_leads = (campaign_doc.total_leads or 0) + 1
        campaign_doc.save(ignore_permissions=True)

    doc.erpnext_lead = lead.name
    doc.status = "Processed"
    doc.processed_on = frappe.utils.now_datetime()
    doc.save(ignore_permissions=True)
    frappe.db.commit()
