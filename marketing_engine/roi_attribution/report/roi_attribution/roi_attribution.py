import frappe
from frappe import _


def execute(filters=None):
    if not filters:
        filters = {}

    columns = [
        {"fieldname": "campaign_name", "fieldtype": "Data", "label": "Campaign", "width": 200},
        {"fieldname": "campaign_type", "fieldtype": "Data", "label": "Type", "width": 100},
        {"fieldname": "total_spend", "fieldtype": "Currency", "label": "Spend", "width": 120},
        {"fieldname": "total_revenue", "fieldtype": "Currency", "label": "Revenue", "width": 120},
        {"fieldname": "roas", "fieldtype": "Float", "label": "ROAS", "width": 80},
        {"fieldname": "total_leads", "fieldtype": "Int", "label": "Leads", "width": 80},
        {"fieldname": "total_conversions", "fieldtype": "Int", "label": "Conversions", "width": 100},
        {"fieldname": "cost_per_lead", "fieldtype": "Currency", "label": "CPL", "width": 100},
        {"fieldname": "cost_per_conversion", "fieldtype": "Currency", "label": "CPA", "width": 100},
    ]

    conditions = "1=1"
    values = {}

    if filters.get("campaign_type"):
        conditions += " AND campaign_type = %(ct)s"
        values["ct"] = filters["campaign_type"]

    if filters.get("from_date"):
        conditions += " AND start_date >= %(from_date)s"
        values["from_date"] = filters["from_date"]

    if filters.get("to_date"):
        conditions += " AND end_date <= %(to_date)s"
        values["to_date"] = filters["to_date"]

    data = frappe.db.sql(f"""
        SELECT
            campaign_name,
            campaign_type,
            total_spend,
            total_revenue,
            roas,
            total_leads,
            total_conversions,
            cost_per_lead,
            cost_per_conversion
        FROM `tabMarketing Campaign`
        WHERE {conditions}
        ORDER BY roas DESC
    """, values, as_dict=True)

    report_summary = []
    if data:
        total_spend = sum(d.total_spend or 0 for d in data)
        total_revenue = sum(d.total_revenue or 0 for d in data)
        avg_roas = total_revenue / total_spend if total_spend else 0
        profitable = len([d for d in data if d.roas and d.roas >= 1])

        report_summary = [
            {"label": "Total Spend", "value": frappe.utils.fmt_money(total_spend), "indicator": "Red"},
            {"label": "Total Revenue", "value": frappe.utils.fmt_money(total_revenue), "indicator": "Green"},
            {"label": "Overall ROAS", "value": f"{avg_roas:.2f}x", "indicator": "Green" if avg_roas >= 2 else "Orange"},
            {"label": "Profitable Campaigns", "value": f"{profitable}/{len(data)}", "indicator": "Green"},
        ]

    return columns, data, None, report_summary
