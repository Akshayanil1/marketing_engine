from frappe import _

def get_data():
    return [
        {
            "module_name": "Meta Ads",
            "color": "#447ab5",
            "icon": "octicon octicon-broadcast",
            "type": "module",
            "label": _("Meta Ads"),
        },
        {
            "module_name": "SEO Tracker",
            "color": "#5e64b1",
            "icon": "octicon octicon-search",
            "type": "module",
            "label": _("SEO Tracker"),
        },
        {
            "module_name": "ROI & Attribution",
            "color": "#2490ef",
            "icon": "octicon octicon-graph",
            "type": "module",
            "label": _("ROI & Attribution"),
        },
    ]
