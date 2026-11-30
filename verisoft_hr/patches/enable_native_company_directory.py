"""Preserve company-wide organizational chart availability on HRMS 16.60."""

import frappe


def execute():
	# One-off migration: subsequent operator settings are respected.
	if frappe.get_meta("HR Settings").has_field("show_org_chart_to_all_employees"):
		frappe.db.set_single_value("HR Settings", "show_org_chart_to_all_employees", 1)
