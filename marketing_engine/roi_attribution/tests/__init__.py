import frappe
from frappe.tests import IntegrationTestCase


class TestRoiAttribution(IntegrationTestCase):
    def test_create_marketing_campaign(self):
        campaign = frappe.get_doc({
            "doctype": "Marketing Campaign",
            "campaign_name": "Q1 Test Campaign",
            "campaign_type": "Meta Ads",
            "total_budget": 5000,
        })
        campaign.insert()
        self.assertEqual(campaign.campaign_type, "Meta Ads")

    def test_calculate_roi(self):
        campaign = frappe.get_doc({
            "doctype": "Marketing Campaign",
            "campaign_name": "ROI Test Campaign",
            "campaign_type": "Meta Ads",
            "total_spend": 1000,
            "total_revenue": 4500,
            "total_leads": 100,
            "total_conversions": 20,
        })
        campaign.calculate_roi()
        self.assertEqual(campaign.roas, 4.5)
        self.assertEqual(campaign.cost_per_lead, 10.0)
        self.assertEqual(campaign.cost_per_conversion, 50.0)
