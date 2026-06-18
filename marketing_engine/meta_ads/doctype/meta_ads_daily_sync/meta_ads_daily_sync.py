import frappe
from frappe.model.document import Document


class MetaAdsDailySync(Document):
    def validate(self):
        if self.impressions and self.clicks:
            self.ctr = round((self.clicks / self.impressions) * 100, 2) if self.impressions > 0 else 0
        if self.clicks and self.spend:
            self.cpc = round(self.spend / self.clicks, 2) if self.clicks > 0 else 0
