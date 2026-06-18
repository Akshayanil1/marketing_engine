import frappe
from frappe import _
import json
import requests


class MetaAdsConnector:
    BASE_URL = "https://graph.facebook.com/v18.0"

    def __init__(self):
        self.access_token = frappe.conf.get("meta_ads_access_token") or frappe.db.get_single_value(
            "Marketing Engine Settings", "meta_access_token"
        )
        if not self.access_token:
            frappe.throw(_("Meta Ads access token not configured. Set it in Marketing Engine Settings."))

    def _get(self, path, params=None):
        if params is None:
            params = {}
        params["access_token"] = self.access_token

        try:
            resp = requests.get(f"{self.BASE_URL}{path}", params=params, timeout=30)
            resp.raise_for_status()
            return resp.json()
        except requests.exceptions.RequestError as e:
            frappe.log_error(f"Meta Ads API error: {e}", "MetaAdsConnector")
            return {"error": str(e)}
        except Exception as e:
            frappe.log_error(f"Meta Ads unexpected error: {e}", "MetaAdsConnector")
            return {"error": str(e)}

    def get_campaign_insights(self, campaign_id, ad_account_id, date_preset="yesterday"):
        path = f"/{campaign_id}/insights"
        params = {
            "fields": "campaign_name,impressions,clicks,spend,actions,ctr,cpc,reach,cost_per_action_type",
            "date_preset": date_preset,
            "level": "campaign",
        }

        data = self._get(path, params)
        if data.get("error"):
            return {"error": data["error"].get("message", str(data["error"]))}

        insights = data.get("data", [])
        if not insights:
            return {
                "spend": 0, "impressions": 0, "clicks": 0,
                "leads": 0, "ctr": 0, "cpc": 0, "reach": 0,
                "objective": "",
            }

        row = insights[0]
        actions = {a["action_type"]: a["value"] for a in row.get("actions", [])}

        impressions = int(row.get("impressions", 0))
        clicks = int(row.get("clicks", 0))
        spend = float(row.get("spend", 0))
        leads = int(actions.get("offsite_conversion.lead", 0) or actions.get("lead", 0) or 0)

        return {
            "spend": spend,
            "impressions": impressions,
            "clicks": clicks,
            "leads": leads,
            "ctr": float(row.get("ctr", 0)),
            "cpc": float(row.get("cpc", 0)),
            "reach": int(row.get("reach", 0)),
            "objective": row.get("objective", ""),
        }

    def get_ad_accounts(self):
        path = "/me/adaccounts"
        params = {
            "fields": "account_id,name,account_status,currency",
        }
        return self._get(path, params)

    def get_campaigns(self, ad_account_id):
        path = f"/{ad_account_id}/campaigns"
        params = {
            "fields": "name,status,objective,daily_budget,start_time,stop_time",
            "limit": 100,
        }
        return self._get(path, params)
