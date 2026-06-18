import frappe
from frappe import _


def execute(filters=None):
    if not filters:
        filters = {}

    columns = [
        {"fieldname": "campaign_name", "fieldtype": "Data", "label": "Campaign", "width": 200},
        {"fieldname": "sync_date", "fieldtype": "Date", "label": "Date", "width": 100},
        {"fieldname": "spend", "fieldtype": "Currency", "label": "Spend", "width": 120},
        {"fieldname": "impressions", "fieldtype": "Int", "label": "Impressions", "width": 120},
        {"fieldname": "clicks", "fieldtype": "Int", "label": "Clicks", "width": 100},
        {"fieldname": "leads", "fieldtype": "Int", "label": "Leads", "width": 80},
        {"fieldname": "ctr", "fieldtype": "Float", "label": "CTR %", "width": 80},
        {"fieldname": "cpc", "fieldtype": "Currency", "label": "CPC", "width": 100},
        {"fieldname": "cost_per_lead", "fieldtype": "Currency", "label": "Cost/Lead", "width": 100},
    ]

    conditions = "1=1"
    values = {}

    if filters.get("campaign"):
        conditions += " AND s.campaign = %(campaign)s"
        values["campaign"] = filters["campaign"]

    if filters.get("from_date"):
        conditions += " AND s.sync_date >= %(from_date)s"
        values["from_date"] = filters["from_date"]

    if filters.get("to_date"):
        conditions += " AND s.sync_date <= %(to_date)s"
        values["to_date"] = filters["to_date"]

    data = frappe.db.sql(f"""
        SELECT
            c.campaign_name,
            s.sync_date,
            s.spend,
            s.impressions,
            s.clicks,
            s.leads,
            s.ctr,
            s.cpc,
            s.cost_per_lead
        FROM `tabMeta Ads Daily Sync` s
        JOIN `tabMeta Ads Campaign` c ON s.campaign = c.name
        WHERE {conditions}
        ORDER BY s.sync_date DESC, c.campaign_name
    """, values, as_dict=True)

    report_summary = []
    if data:
        total_spend = sum(d.spend or 0 for d in data)
        total_leads = sum(d.leads or 0 for d in data)
        total_clicks = sum(d.clicks or 0 for d in data)
        total_impressions = sum(d.impressions or 0 for d in data)

        report_summary = [
            {"label": "Total Spend", "value": frappe.utils.fmt_money(total_spend), "indicator": "Red"},
            {"label": "Total Leads", "value": total_leads, "indicator": "Green"},
            {"label": "Avg CPC", "value": frappe.utils.fmt_money(total_spend / total_clicks) if total_clicks else "N/A", "indicator": "Blue"},
            {"label": "Avg CPL", "value": frappe.utils.fmt_money(total_spend / total_leads) if total_leads else "N/A", "indicator": "Orange"},
        ]

    return columns, data, None, report_summary
