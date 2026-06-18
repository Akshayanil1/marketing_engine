import frappe
from frappe import _


def fetch_all_rankings():
    from marketing_engine.seo_tracker.connector import fetch_all_rankings as _fetch_all
    return _fetch_all()


def fetch_single_keyword(keyword_name):
    frappe.enqueue(
        "marketing_engine.seo_tracker.connector.fetch_rank_for_keyword",
        keyword_name=keyword_name,
        queue="default",
        timeout=300,
    )
    return f"Queued rank check for {keyword_name}"
