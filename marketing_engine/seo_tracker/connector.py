import frappe
from frappe import _
import requests
import re
import time
import random


class SEORankChecker:
    GOOGLE_SEARCH_URL = "https://www.google.com/search"

    def __init__(self, country="us", language="en"):
        self.country = country
        self.language = language
        self.headers = {
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
            ),
            "Accept-Language": f"{language}-{country.upper()},{language};q=0.9",
        }

    def check_google_rank(self, keyword, target_url, num_results=100):
        try:
            params = {
                "q": keyword,
                "gl": self.country,
                "hl": self.language,
                "num": min(num_results, 10),
            }

            resp = requests.get(
                self.GOOGLE_SEARCH_URL,
                params=params,
                headers=self.headers,
                timeout=15,
            )
            resp.raise_for_status()

            html = resp.text
            urls = re.findall(r'https?://[^\s"<>]+', html)

            normalized_target = target_url.rstrip("/").lower()
            for i, url in enumerate(urls):
                normalized_url = url.rstrip("/").lower()
                if normalized_target in normalized_url or normalized_url in normalized_target:
                    return i + 1, url

            return None, None

        except Exception as e:
            frappe.log_error(f"SEO rank check failed for '{keyword}': {e}", "SEO Rank Checker")
            return None, None


def fetch_rank_for_keyword(keyword_name):
    doc = frappe.get_doc("SEO Keyword", keyword_name)
    if not doc.is_active:
        return

    checker = SEORankChecker(country=doc.country or "us", language=doc.language or "en")
    position, url_found = checker.check_google_rank(doc.keyword, doc.target_url)

    today = frappe.utils.today()

    existing_history = None
    for row in doc.rank_history:
        if str(row.check_date) == today:
            existing_history = row
            break

    previous_position = doc.current_position

    if position is not None:
        change = 0
        if previous_position:
            change = previous_position - position

        if existing_history:
            existing_history.position = position
            existing_history.url_found = url_found
            existing_history.change = change
        else:
            doc.append("rank_history", {
                "check_date": today,
                "position": position,
                "url_found": url_found,
                "change": change,
                "search_engine": doc.search_engine,
            })

        doc.previous_position = previous_position
        doc.current_position = position
        doc.position_change = change

        if not doc.best_position or position < doc.best_position:
            doc.best_position = position

    doc.last_checked = frappe.utils.now_datetime()
    doc.save(ignore_permissions=True)
    frappe.db.commit()

    return {
        "keyword": doc.keyword,
        "position": position,
        "url_found": url_found,
    }


def fetch_all_rankings():
    keywords = frappe.get_all(
        "SEO Keyword",
        filters={"is_active": 1},
        fields=["name"],
    )

    results = []
    for kw in keywords:
        try:
            result = fetch_rank_for_keyword(kw.name)
            results.append(result)
            time.sleep(random.uniform(2, 5))
        except Exception as e:
            frappe.log_error(
                f"Failed to check rank for {kw.name}: {e}",
                "SEO Rank Tracker",
            )

    frappe.msgprint(
        _("SEO rank check completed for {0} keyword(s)").format(len(results)),
        alert=True,
    )

    return results
