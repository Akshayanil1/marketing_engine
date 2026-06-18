import frappe
from frappe.model.document import Document


class MarketingAttributionReport(Document):
    def validate(self):
        spend = self.period_spend or 0
        revenue = self.period_revenue or 0
        self.period_roas = round(revenue / spend, 2) if spend > 0 else 0

        self.cumulative_roas = round(
            self.cumulative_revenue / self.cumulative_spend, 2
        ) if self.cumulative_spend and self.cumulative_spend > 0 else 0
