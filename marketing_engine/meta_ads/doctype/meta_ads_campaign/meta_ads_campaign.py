import frappe
from frappe.model.document import Document


class MetaAdsCampaign(Document):
    def validate(self):
        if self.end_date and self.start_date and self.end_date < self.start_date:
            frappe.throw("End Date cannot be before Start Date")

    def after_insert(self):
        frappe.msgprint(
            f"Campaign '{self.campaign_name}' created. Sync will start on next daily run.",
            alert=True,
        )
