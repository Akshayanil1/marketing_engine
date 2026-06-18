frappe.ui.form.on("Meta Ads Campaign", {
    refresh: function(frm) {
        if (frm.doc.campaign_id) {
            frm.add_custom_button(__("Sync Now"), function() {
                frappe.call({
                    method: "marketing_engine.meta_ads.tasks.sync_single_campaign",
                    args: { campaign_name: frm.doc.name },
                    callback: function(r) {
                        if (r.message) {
                            frappe.msgprint(__("Sync started: " + r.message));
                        }
                    }
                });
            }, __("Actions"));
        }
    }
});
