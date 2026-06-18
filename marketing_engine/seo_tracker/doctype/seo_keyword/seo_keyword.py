import frappe
from frappe.model.document import Document


class SeoKeyword(Document):
    def validate(self):
        if self.target_url and not self.target_url.startswith(("http://", "https://")):
            frappe.throw("Target URL must start with http:// or https://")
