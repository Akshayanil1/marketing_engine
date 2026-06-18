import frappe
from frappe.tests import IntegrationTestCase


class TestSeoTracker(IntegrationTestCase):
    def test_create_keyword(self):
        keyword = frappe.get_doc({
            "doctype": "SEO Keyword",
            "keyword": "erpnext tutorial",
            "target_url": "https://example.com/erpnext-tutorial",
            "search_engine": "Google",
            "country": "us",
            "is_active": 1,
        })
        keyword.insert()
        self.assertEqual(keyword.is_active, 1)

    def test_rank_history_item(self):
        keyword = frappe.get_doc({
            "doctype": "SEO Keyword",
            "keyword": "frappe framework",
            "target_url": "https://example.com/frappe",
        })
        keyword.insert()

        keyword.append("rank_history", {
            "check_date": frappe.utils.today(),
            "position": 15,
            "url_found": "https://example.com/frappe",
            "change": 0,
            "search_engine": "Google",
        })
        keyword.save()

        self.assertEqual(len(keyword.rank_history), 1)
        self.assertEqual(keyword.rank_history[0].position, 15)
