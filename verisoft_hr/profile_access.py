"""Keep bank privacy and approved EDCR changes on HRMS 16.60 profile APIs."""

import frappe
from frappe import _

from verisoft_hr.employee_bank_access import BANK_PERMLEVEL


def _is_hr():
	return frappe.session.user == "Administrator" or "HR User" in frappe.get_roles()


def _can_read_bank(employee):
	doc = frappe.get_doc("Employee", employee)
	return doc.has_permission("read") and BANK_PERMLEVEL in doc.get_permlevel_access("read")


def _filter_private(values, employee):
	if not _can_read_bank(employee):
		values.update(bank={}, bank_request=None, bank_decided=None)
	return values


@frappe.whitelist()
def get_profile(employee=None):
	from hrms.hr.page.employee_profile.employee_profile import get_profile as original

	result = original(employee)
	if "private" in result:
		# Keep the response shape expected by the Vue BankSection, without values.
		_filter_private(result["private"], result["card"]["id"])
	if not _is_hr():
		result["can_edit_details"] = False
		result["can_manage"] = False
	return result


@frappe.whitelist()
def get_bank_number(employee, request=None):
	from hrms.hr.page.employee_profile.employee_profile import get_bank_number as original

	if not _can_read_bank(employee):
		frappe.throw(_("Not permitted"), frappe.PermissionError)
	return original(employee, request)


@frappe.whitelist()
def save_details(values, employee=None):
	from hrms.hr.page.employee_profile.employee_profile import save_details as original

	if not _is_hr():
		use_edcr()
	return original(values, employee)


@frappe.whitelist()
def use_edcr(values=None, name=None):
	frappe.throw(_("Please use Employee Data Change Request for changes to employee details."))


def prevent_native_bank_request(doc, method=None):
	# Also guard direct REST inserts, not only the profile button.
	use_edcr()


def _private_action(method, target_employee=None, **values):
	# These native document/asset actions also return get_private(), bypassing
	# Employee field permissions. Filter every such response consistently.
	from hrms.hr.page.employee_profile import employee_profile as native

	result = getattr(native, method)(**values)
	return _filter_private(result, target_employee or native.get_user_employee())


@frappe.whitelist()
def request_asset(values, name=None):
	return _private_action("request_asset", values=values, name=name)


@frappe.whitelist()
def withdraw_request(doctype, name):
	return _private_action("withdraw_request", doctype=doctype, name=name)


@frappe.whitelist()
def review_request(doctype, name, status, reason=None):
	if doctype not in ("Bank Details Change Request", "Asset Request"):
		frappe.throw(_("Not permitted"), frappe.PermissionError)
	doc = frappe.get_doc(doctype, name)
	doc.check_permission("submit")
	return _private_action("review_request", target_employee=doc.employee,
		doctype=doctype, name=name, status=status, reason=reason)


@frappe.whitelist()
def upload_document(document_type, file_url, document_number=None, expiry_date=None, employee=None):
	return _private_action("upload_document", target_employee=employee, **{
		"employee": employee, "document_type": document_type, "file_url": file_url,
		"document_number": document_number, "expiry_date": expiry_date,
	})


@frappe.whitelist()
def review_document(employee, document_type, status, remarks=None):
	return _private_action("review_document", target_employee=employee, **{
		"employee": employee, "document_type": document_type, "status": status, "remarks": remarks,
	})


@frappe.whitelist()
def request_document(employee, document_type, due_date=None):
	return _private_action("request_document", target_employee=employee, **{
		"employee": employee, "document_type": document_type, "due_date": due_date,
	})


@frappe.whitelist()
def remove_document(document_type, employee=None):
	return _private_action("remove_document", target_employee=employee, **{
		"employee": employee, "document_type": document_type,
	})
