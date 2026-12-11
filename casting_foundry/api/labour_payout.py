import frappe
from frappe import _


@frappe.whitelist()
def create_labour_payout(employee, payroll_date, salary_component="Foundry Piece Rate"):
	"""Aggregate unpaid submitted Foundry Labour Entries for an employee into Additional Salary once."""
	entries = frappe.get_all(
		"Foundry Labour Entry",
		filters={"employee": employee, "docstatus": 1, "paid": 0},
		fields=["name", "total_amount"],
	)
	if not entries:
		frappe.throw(_("No unpaid submitted Foundry Labour Entries found for {0}.").format(employee))

	total = sum((e.total_amount or 0.0) for e in entries)
	company = frappe.db.get_value("Employee", employee, "company")
	sal = frappe.get_doc(
		{
			"doctype": "Additional Salary",
			"employee": employee,
			"company": company,
			"salary_component": salary_component,
			"payroll_date": payroll_date,
			"amount": total,
		}
	)
	sal.insert(ignore_permissions=True)
	for e in entries:
		frappe.db.set_value("Foundry Labour Entry", e.name, "paid", 1)
	return sal.name
