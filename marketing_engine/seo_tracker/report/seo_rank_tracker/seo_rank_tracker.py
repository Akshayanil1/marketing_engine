import frappe
from frappe import _


def execute(filters=None):
    if not filters:
        filters = {}

    columns = [
        {"fieldname": "keyword", "fieldtype": "Data", "label": "Keyword", "width": 200},
        {"fieldname": "target_url", "fieldtype": "Data", "label": "Target URL", "width": 250},
        {"fieldname": "current_position", "fieldtype": "Int", "label": "Current #", "width": 80},
        {"fieldname": "previous_position", "fieldtype": "Int", "label": "Prev #", "width": 80},
        {"fieldname": "position_change", "fieldtype": "Int", "label": "Change", "width": 80},
        {"fieldname": "best_position", "fieldtype": "Int", "label": "Best #", "width": 80},
        {"fieldname": "last_checked", "fieldtype": "Datetime", "label": "Last Checked", "width": 150},
    ]

    conditions = "is_active = 1"
    values = {}

    if filters.get("keyword"):
        conditions += " AND keyword LIKE %(keyword)s"
        values["keyword"] = f"%{filters['keyword']}%"

    if filters.get("search_engine"):
        conditions += " AND search_engine = %(se)s"
        values["se"] = filters["search_engine"]

    data = frappe.db.sql(f"""
        SELECT
            keyword,
            target_url,
            current_position,
            previous_position,
            position_change,
            best_position,
            last_checked
        FROM `tabSEO Keyword`
        WHERE {conditions}
        ORDER BY current_position ASC
    """, values, as_dict=True)

    report_summary = []
    if data:
        ranked = [d for d in data if d.current_position]
        avg_pos = sum(d.current_position for d in ranked) / len(ranked) if ranked else 0
        top10 = len([d for d in ranked if d.current_position <= 10])
        improved = len([d for d in data if d.position_change and d.position_change > 0])

        report_summary = [
            {"label": "Keywords Tracked", "value": len(data), "indicator": "Blue"},
            {"label": "Avg Position", "value": f"{avg_pos:.1f}", "indicator": "Orange" if avg_pos > 10 else "Green"},
            {"label": "In Top 10", "value": top10, "indicator": "Green"},
            {"label": "Improved", "value": improved, "indicator": "Green"},
        ]

    return columns, data, None, report_summary
