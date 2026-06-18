import frappe
from frappe.tests import IntegrationTestCase


class TestMetaAds(IntegrationTestCase):
    def test_create_campaign(self):
        campaign = frappe.get_doc({
            "doctype": "Meta Ads Campaign",
            "campaign_name": "Test Campaign",
            "campaign_id": "120330000000000",
            "ad_account_id": "act_123456",
            "status": "Active",
        })
        campaign.insert()
        self.assertEqual(campaign.status, "Active")

    def test_daily_sync_creation(self):
        campaign = frappe.get_doc({
            "doctype": "Meta Ads Campaign",
            "campaign_name": "Sync Test Campaign",
            "campaign_id": "120330000000001",
            "ad_account_id": "act_123457",
        })
        campaign.insert()

        sync = frappe.get_doc({
            "doctype": "Meta Ads Daily Sync",
            "campaign": campaign.name,
            "sync_date": frappe.utils.today(),
            "spend": 100.50,
            "impressions": 5000,
            "clicks": 150,
            "leads": 10,
        })
        sync.insert()
        self.assertEqual(sync.ctr, 3.0)
        self.assertAlmostEqual(sync.cpc, 0.67, places=2)
