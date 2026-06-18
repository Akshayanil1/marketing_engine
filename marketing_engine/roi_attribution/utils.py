import frappe
from frappe import _


def mark_invoice_attribution(doc, method):
    lead = doc.get("lead") or doc.get("customer")

    if not lead:
        return

    campaign_name = frappe.db.get_value("Lead", lead, "campaign_name") if frappe.db.exists("Lead", lead) else None

    if not campaign_name:
        return

    marketing_campaign = frappe.db.get_value(
        "Marketing Campaign",
        {"linked_meta_campaign": campaign_name},
        "name",
    ) or campaign_name

    doc.db_set("marketing_campaign", marketing_campaign, update_modified=False)

    _update_campaign_revenue(marketing_campaign, doc.grand_total or 0, 1)

    frappe.db.commit()


def unmark_invoice_attribution(doc, method):
    campaign = doc.get("marketing_campaign")
    if campaign:
        _update_campaign_revenue(campaign, -(doc.grand_total or 0), -1)
        doc.db_set("marketing_campaign", "", update_modified=False)
        frappe.db.commit()


def mark_quotation_attribution(doc, method):
    lead = doc.get("lead")
    if lead:
        campaign_name = frappe.db.get_value("Lead", lead, "campaign_name")
        if campaign_name:
            marketing_campaign = frappe.db.get_value(
                "Marketing Campaign",
                {"linked_meta_campaign": campaign_name},
                "name",
            ) or campaign_name
            doc.db_set("marketing_campaign", marketing_campaign, update_modified=False)
            frappe.db.commit()


def _update_campaign_revenue(campaign_name, revenue_delta, conversion_delta):
    if not frappe.db.exists("Marketing Campaign", campaign_name):
        return

    doc = frappe.get_doc("Marketing Campaign", campaign_name)
    doc.total_revenue = (doc.total_revenue or 0) + revenue_delta
    doc.total_conversions = (doc.total_conversions or 0) + conversion_delta
    doc.calculate_roi()
    doc.save(ignore_permissions=True)


def get_roas_for_invoice(invoice_doc):
    campaign = invoice_doc.get("marketing_campaign")
    if not campaign:
        return {"roas": 0, "spend": 0, "revenue": 0}

    doc = frappe.get_doc("Marketing Campaign", campaign)
    return {
        "roas": doc.roas or 0,
        "spend": doc.total_spend or 0,
        "revenue": doc.total_revenue or 0,
    }
