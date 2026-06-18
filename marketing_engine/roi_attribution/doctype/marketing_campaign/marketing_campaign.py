import frappe
from frappe.model.document import Document


class MarketingCampaign(Document):
    def validate(self):
        if self.end_date and self.start_date and self.end_date < self.start_date:
            frappe.throw("End Date cannot be before Start Date")

    def calculate_roi(self):
        spend = self.total_spend or 0
        revenue = self.total_revenue or 0

        self.roas = round(revenue / spend, 2) if spend > 0 else 0
        self.cost_per_lead = round(spend / self.total_leads, 2) if self.total_leads else 0
        self.cost_per_conversion = round(spend / self.total_conversions, 2) if self.total_conversions else 0
