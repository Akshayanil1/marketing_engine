import frappe
from frappe import _


def refresh_attribution_cache():
    campaigns = frappe.get_all("Marketing Campaign", fields=["name"])

    for campaign in campaigns:
        try:
            _recalculate_campaign(campaign.name)
        except Exception as e:
            frappe.log_error(
                f"Failed to refresh attribution for {campaign.name}: {e}",
                "Attribution Cache Refresh",
            )


def _recalculate_campaign(campaign_name):
    doc = frappe.get_doc("Marketing Campaign", campaign_name)

    if doc.linked_meta_campaign:
        meta_doc = frappe.get_doc("Meta Ads Campaign", doc.linked_meta_campaign)
        doc.total_spend = meta_doc.total_spend or 0
        doc.total_leads = meta_doc.total_leads or 0

    invoices = frappe.db.sql("""
        SELECT SUM(grand_total) as revenue, COUNT(*) as count
        FROM `tabSales Invoice`
        WHERE marketing_campaign = %s
        AND docstatus = 1
    """, (campaign_name,), as_dict=True)

    if invoices and invoices[0].revenue:
        doc.total_revenue = invoices[0].revenue
        doc.total_conversions = invoices[0].count

    doc.calculate_roi()
    doc.save(ignore_permissions=True)
    frappe.db.commit()
