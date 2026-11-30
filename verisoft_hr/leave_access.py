"""Eligibility for the contractor absence type, without widening document access."""

import frappe
from frappe import _

LEAVE_TYPE = "Nepřítomnost"
EMPLOYMENT_TYPE = "IČO"
ICO_RESTRICTED_TYPES = frozenset({
	"Lékař",
	"Doprovod k lékaři",
	"Nemoc",
	"Překážka na straně zaměstnance",
	"Neplacené volno",
	"Ošetřování člena rodiny (OČR)",
})


def _is_hr():
	return frappe.session.user == "Administrator" or "HR User" in frappe.get_roles()


def _employee(employee):
	return frappe.db.get_value(
		"Employee", employee, ["employment_type", "user_id"], as_dict=True
	) if employee else None


def _can_request(employee):
	return _is_hr() or employee.user_id == frappe.session.user


def _can_review(previous, employee, leave_approver, leave_type=LEAVE_TYPE):
	# Trust the saved request, not an approver/employee supplied by the caller.
	return bool(
		previous
		and previous.employee == employee
		and previous.leave_type == leave_type
		and previous.leave_approver == frappe.session.user
		and leave_approver == previous.leave_approver
		and "Leave Approver" in frappe.get_roles()
	)


def validate_request(doc, method=None):
	if doc.leave_type != LEAVE_TYPE and doc.leave_type not in ICO_RESTRICTED_TYPES:
		return
	# Cancellation must remain possible if HR later changes Employment Type.
	if doc.docstatus == 2:
		return
	individual = _employee(doc.employee)
	if doc.leave_type in ICO_RESTRICTED_TYPES:
		if not individual or individual.employment_type != EMPLOYMENT_TYPE or _is_hr():
			return
		if individual.user_id != frappe.session.user and _can_review(
			doc.get_doc_before_save(), doc.employee, doc.leave_approver, doc.leave_type
		):
			return
		frappe.throw(_("This leave type is not available to IČO employees. Please select Nepřítomnost."))
	if not individual or individual.employment_type != EMPLOYMENT_TYPE:
		frappe.throw(_("Nepřítomnost is available only for Employment Type IČO."))
	if _can_request(individual):
		return
	previous = doc.get_doc_before_save()
	if _can_review(previous, doc.employee, doc.leave_approver):
		return
	frappe.throw(_("Only the employee, HR User or the assigned approver may handle this request."), frappe.PermissionError)


@frappe.whitelist()
def get_leave_details(employee, date, for_salary_slip=False, leave_application=None):
	# Preserve upstream authorization, allocations and response shape.
	from hrms.hr.doctype.leave_application.leave_application import get_leave_details as original

	result = original(employee, date, for_salary_slip, leave_application)
	individual = _employee(employee)
	allowed = bool(individual and individual.employment_type == EMPLOYMENT_TYPE)
	if allowed and not _can_request(individual):
		previous = frappe.get_doc("Leave Application", leave_application) if leave_application else None
		allowed = _can_review(previous, employee, previous.leave_approver if previous else None)
	if not allowed:
		result["lwps"] = [name for name in result["lwps"] if name != LEAVE_TYPE]
	if individual and individual.employment_type == EMPLOYMENT_TYPE and not _is_hr():
		excluded = set(ICO_RESTRICTED_TYPES)
		if leave_application and individual.user_id != frappe.session.user:
			previous = frappe.get_doc("Leave Application", leave_application)
			if _can_review(previous, employee, previous.leave_approver, previous.leave_type):
				excluded.discard(previous.leave_type)
		result["lwps"] = [name for name in result["lwps"] if name not in excluded]
		result["leave_allocation"] = {
			name: value for name, value in result["leave_allocation"].items() if name not in excluded
		}
	return result
