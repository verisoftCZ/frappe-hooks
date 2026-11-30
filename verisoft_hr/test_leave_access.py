"""Synthetic eligibility tests; no business records or outgoing mail."""

import unittest
from types import SimpleNamespace
from unittest.mock import Mock, patch

import frappe
from verisoft_hr import leave_access as access


class TestLeaveAccess(unittest.TestCase):
	def setUp(self):
		self.user = "self@example.test"
		self.roles = ["Employee"]
		self.individual = SimpleNamespace(employment_type="IČO", user_id=self.user)
		self.doc = Mock(employee="SYNTHETIC", leave_type=access.LEAVE_TYPE,
			docstatus=0, leave_approver="approver@example.test")
		self.doc.get_doc_before_save.return_value = None
		self.original = Mock(return_value={"lwps": [access.LEAVE_TYPE, "Other"], "leave_allocation": {}})
		def throw(message, exc=frappe.ValidationError):
			raise exc(message)
		for target, value in [
			("frappe.throw", throw),
			("verisoft_hr.leave_access._", lambda message: message),
			("frappe.session", SimpleNamespace(user=self.user)),
			("frappe.get_roles", lambda: self.roles),
			("verisoft_hr.leave_access._employee", lambda employee: self.individual),
			("hrms.hr.doctype.leave_application.leave_application.get_leave_details", self.original),
		]:
			p = patch(target, value); p.start(); self.addCleanup(p.stop)

	def reject(self):
		with self.assertRaises(frappe.ValidationError):
			access.validate_request(self.doc)

	def test_own_ico_request(self):
		access.validate_request(self.doc)

	def test_other_types_unchanged(self):
		self.doc.leave_type = "Other"
		self.individual = None
		access.validate_request(self.doc)

	def test_hpp_rejected(self):
		self.individual.employment_type = "HPP"
		self.reject()

	def test_missing_employee_rejected(self):
		self.individual = None
		self.reject()

	def test_hr_can_request_for_ico(self):
		self.roles = ["HR User"]
		self.individual.user_id = "other@example.test"
		access.validate_request(self.doc)

	def test_hr_cannot_request_for_hpp(self):
		self.roles = ["HR User"]
		self.individual.employment_type = "HPP"
		self.reject()

	def test_manager_cannot_create_for_another_employee(self):
		self.roles = ["Employee", "Leave Approver"]
		self.individual.user_id = "other@example.test"
		with self.assertRaises(frappe.PermissionError):
			access.validate_request(self.doc)

	def review(self):
		self.roles = ["Leave Approver"]
		self.individual.user_id = "other@example.test"
		self.doc.leave_approver = self.user
		self.doc.get_doc_before_save.return_value = SimpleNamespace(
			employee=self.doc.employee, leave_type=access.LEAVE_TYPE, leave_approver=self.user)

	def test_assigned_approver_can_review(self):
		self.review()
		access.validate_request(self.doc)

	def test_approver_cannot_change_employee(self):
		self.review()
		self.doc.employee = "DIFFERENT"
		with self.assertRaises(frappe.PermissionError):
			access.validate_request(self.doc)

	def test_approver_cannot_assign_self(self):
		self.review()
		self.doc.get_doc_before_save.return_value.leave_approver = "other@example.test"
		with self.assertRaises(frappe.PermissionError):
			access.validate_request(self.doc)

	def test_cancellation_survives_employment_type_change(self):
		self.doc.docstatus = 2
		self.individual.employment_type = "HPP"
		access.validate_request(self.doc)

	def test_ico_dropdown(self):
		self.assertIn(access.LEAVE_TYPE, access.get_leave_details("SYNTHETIC", "2030-01-01")["lwps"])

	def test_hpp_dropdown(self):
		self.individual.employment_type = "HPP"
		self.assertEqual(access.get_leave_details("SYNTHETIC", "2030-01-01")["lwps"], ["Other"])

	def test_manager_dropdown_for_other_employee(self):
		self.individual.user_id = "other@example.test"
		self.assertNotIn(access.LEAVE_TYPE, access.get_leave_details("SYNTHETIC", "2030-01-01")["lwps"])

	def test_upstream_authorization_is_not_bypassed(self):
		self.original.side_effect = frappe.PermissionError
		with self.assertRaises(frappe.PermissionError):
			access.get_leave_details("SYNTHETIC", "2030-01-01")

	def test_before_submit_uses_same_guard(self):
		self.doc.docstatus = 1
		self.individual.employment_type = "HPP"
		self.reject()

	def restricted_choices(self):
		self.original.return_value = {
			"lwps": [access.LEAVE_TYPE, *sorted(access.ICO_RESTRICTED_TYPES), "Other"],
			"leave_allocation": {name: {} for name in access.ICO_RESTRICTED_TYPES},
		}

	def test_all_six_types_hidden_for_ico(self):
		self.restricted_choices()
		result = access.get_leave_details("SYNTHETIC", "2030-01-01")
		self.assertEqual(result["lwps"], [access.LEAVE_TYPE, "Other"])
		self.assertEqual(result["leave_allocation"], {})

	def test_all_six_types_rejected_for_ico(self):
		for name in access.ICO_RESTRICTED_TYPES:
			with self.subTest(leave_type=name):
				self.doc.leave_type = name
				self.reject()

	def test_restricted_types_unchanged_for_hpp_and_dpp(self):
		for employment_type in ["HPP", "DPP/DPČ"]:
			self.individual.employment_type = employment_type
			self.restricted_choices()
			result = access.get_leave_details("SYNTHETIC", "2030-01-01")
			self.assertTrue(access.ICO_RESTRICTED_TYPES.issubset(result["lwps"]))
			for name in access.ICO_RESTRICTED_TYPES:
				self.doc.leave_type = name
				access.validate_request(self.doc)

	def test_hr_can_use_all_six_for_ico(self):
		self.roles = ["Employee", "HR User"]
		self.restricted_choices()
		result = access.get_leave_details("SYNTHETIC", "2030-01-01")
		self.assertTrue(access.ICO_RESTRICTED_TYPES.issubset(result["lwps"]))
		for name in access.ICO_RESTRICTED_TYPES:
			self.doc.leave_type = name
			access.validate_request(self.doc)

	def test_manager_may_review_saved_restricted_type(self):
		self.review()
		for name in access.ICO_RESTRICTED_TYPES:
			self.doc.leave_type = name
			previous = self.doc.get_doc_before_save.return_value
			previous.leave_type = name
			access.validate_request(self.doc)
			self.restricted_choices()
			with patch.object(frappe, "get_doc", return_value=previous):
				result = access.get_leave_details("SYNTHETIC", "2030-01-01", leave_application="EXISTING")
				self.assertIn(name, result["lwps"])
				self.assertFalse((access.ICO_RESTRICTED_TYPES - {name}).intersection(result["lwps"]))

	def test_manager_cannot_create_restricted_type_for_ico(self):
		self.roles = ["Leave Approver"]
		self.individual.user_id = "other@example.test"
		for name in access.ICO_RESTRICTED_TYPES:
			self.doc.leave_type = name
			self.reject()

	def test_self_approver_cannot_bypass_ico_restriction(self):
		self.review()
		self.individual.user_id = self.user
		self.doc.leave_type = "Lékař"
		self.doc.get_doc_before_save.return_value.leave_type = "Lékař"
		self.reject()

	def test_restricted_type_cancellation_allowed(self):
		self.doc.leave_type = "Lékař"
		self.doc.docstatus = 2
		access.validate_request(self.doc)
