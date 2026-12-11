import frappe


def execute(filters=None):
	columns = [
		{"label": "Test Bar", "fieldname": "name", "fieldtype": "Link", "options": "Foundry Test Bar QC", "width": 130},
		{"label": "Heat", "fieldname": "heat", "fieldtype": "Link", "options": "Foundry Heat", "width": 130},
		{"label": "Grade", "fieldname": "metal_grade", "fieldtype": "Data", "width": 100},
		{"label": "Sample Date", "fieldname": "sample_date", "fieldtype": "Date", "width": 100},
		{"label": "Result", "fieldname": "result", "fieldtype": "Data", "width": 100},
		{"label": "Retest Of", "fieldname": "retest_of", "fieldtype": "Link", "options": "Foundry Test Bar QC", "width": 130},
	]
	data = frappe.get_all(
		"Foundry Test Bar QC",
		fields=["name", "heat", "metal_grade", "sample_date", "result", "retest_of"],
		order_by="sample_date desc",
	)
	return columns, data
