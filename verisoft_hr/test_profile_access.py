"""Regression tests for HRMS 16.60 API compatibility and bank privacy."""

import copy
import unittest
from types import SimpleNamespace
from unittest.mock import Mock, patch

import frappe
from verisoft_hr import organizational_chart, profile_access as access


class TestProfileAccess(unittest.TestCase):
	def setUp(self):
		self.session = SimpleNamespace(user="employee@example.test")
		self.roles = ["Employee"]
		self.doc = Mock()
		self.doc.has_permission.return_value = True
		self.doc.get_permlevel_access.return_value = [0, 2]
		self.profile = {
			"card": {"id": "SYNTHETIC"}, "is_self": True,
			"can_edit_details": True, "can_manage": True,
			"private": {"bank": {"bank_ac_no": "MASKED"},
				"bank_request": {"name": "REQUEST"}, "bank_decided": {"name": "DECIDED"}},
		}
		def throw(message, exc=frappe.ValidationError):
			raise exc(message)
		for target, value in [
			("frappe.session", self.session), ("frappe.get_roles", lambda: self.roles),
			("frappe.get_doc", Mock(return_value=self.doc)), ("frappe.throw", throw),
			("verisoft_hr.profile_access._", lambda message: message),
		]:
			p = patch(target, value); p.start(); self.addCleanup(p.stop)

	def profile_result(self):
		with patch("hrms.hr.page.employee_profile.employee_profile.get_profile",
			return_value=copy.deepcopy(self.profile)):
			return access.get_profile("SYNTHETIC")

	def test_self_bank_read_preserved(self):
		self.assertEqual(self.profile_result()["private"]["bank"]["bank_ac_no"], "MASKED")

	def test_manager_bank_and_requests_removed(self):
		self.doc.get_permlevel_access.return_value = [0]
		private = self.profile_result()["private"]
		self.assertEqual(private["bank"], {})
		self.assertIsNone(private["bank_request"])
		self.assertIsNone(private["bank_decided"])

	def test_record_permission_required_for_bank(self):
		self.doc.has_permission.return_value = False
		self.assertFalse(access._can_read_bank("SYNTHETIC"))

	def test_non_hr_edit_buttons_disabled(self):
		result = self.profile_result()
		self.assertFalse(result["can_edit_details"])
		self.assertFalse(result["can_manage"])

	def test_hr_edit_buttons_preserved(self):
		self.roles = ["HR User"]
		self.assertTrue(self.profile_result()["can_edit_details"])

	def test_public_profile_stays_public(self):
		self.profile.pop("private")
		self.assertNotIn("private", self.profile_result())

	def test_direct_self_edits_blocked(self):
		with patch("hrms.hr.page.employee_profile.employee_profile.save_details") as original:
			with self.assertRaises(frappe.ValidationError):
				access.save_details({"cell_number": "SYNTHETIC"})
			original.assert_not_called()

	def test_hr_edits_delegate_with_original_permission_checks(self):
		self.roles = ["HR User"]
		with patch("hrms.hr.page.employee_profile.employee_profile.save_details") as original:
			access.save_details({"cell_number": "SYNTHETIC"}, "SYNTHETIC")
			original.assert_called_once_with({"cell_number": "SYNTHETIC"}, "SYNTHETIC")

	def test_manager_bank_reveal_blocked(self):
		self.doc.get_permlevel_access.return_value = [0]
		with patch("hrms.hr.page.employee_profile.employee_profile.get_bank_number") as original:
			with self.assertRaises(frappe.PermissionError):
				access.get_bank_number("SYNTHETIC")
			original.assert_not_called()

	def test_self_bank_reveal_delegates_and_keeps_access_log(self):
		with patch("hrms.hr.page.employee_profile.employee_profile.get_bank_number") as original:
			access.get_bank_number("SYNTHETIC")
			original.assert_called_once_with("SYNTHETIC", None)

	def test_native_bank_request_requires_edcr(self):
		with self.assertRaises(frappe.ValidationError):
			access.use_edcr({"bank_ac_no": "SYNTHETIC"})
		with self.assertRaises(frappe.ValidationError):
			access.prevent_native_bank_request(Mock())

	def test_chart_delegates_new_contract(self):
		with patch("hrms.hr.page.organizational_chart.organizational_chart.get_children") as original:
			organizational_chart.get_children(company="SYNTHETIC", parent="PARENT")
			original.assert_called_once_with(company="SYNTHETIC", parent="PARENT")

	def test_document_actions_filter_bank_and_pass_target(self):
		self.doc.get_permlevel_access.return_value = [0]
		from hrms.hr.page.employee_profile import employee_profile as native
		cases = [
			("upload_document", {"employee": "TARGET", "document_type": "TYPE", "file_url": "/private/file"}),
			("review_document", {"employee": "TARGET", "document_type": "TYPE", "status": "Verified"}),
			("request_document", {"employee": "TARGET", "document_type": "TYPE"}),
			("remove_document", {"employee": "TARGET", "document_type": "TYPE"}),
		]
		for method, values in cases:
			with self.subTest(method=method), patch.object(native, method,
				return_value=copy.deepcopy(self.profile["private"])) as original:
				result = getattr(access, method)(**values)
				self.assertEqual(result["bank"], {})
				self.assertEqual(original.call_args.kwargs["employee"], "TARGET")

	def test_asset_responses_filter_bank(self):
		self.doc.get_permlevel_access.return_value = [0]
		from hrms.hr.page.employee_profile import employee_profile as native
		with patch.object(native, "get_user_employee", return_value="SELF"):
			for method, values in [("request_asset", {"values": {}}),
				("withdraw_request", {"doctype": "Asset Request", "name": "REQUEST"})]:
				with patch.object(native, method, return_value=copy.deepcopy(self.profile["private"])):
					self.assertEqual(getattr(access, method)(**values)["bank"], {})
