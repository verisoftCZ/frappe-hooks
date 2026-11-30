"""Use the company-scoped directory API introduced in HRMS 16.60."""

import frappe


@frappe.whitelist()
def get_children(company: str, parent: str | None = None):
	# Native authorization and response shape must stay in sync with the new UI.
	from hrms.hr.page.organizational_chart.organizational_chart import get_children as original

	return original(company=company, parent=parent)
