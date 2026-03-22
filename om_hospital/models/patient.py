from odoo import api, fields, models


class Patient(models.Model):
    _name = 'hospital.patient'
    _description = 'Patient information'

    name = fields.Char(string="Patient Name", required=True)
    age = fields.Integer(string="Age")
    gender = fields.Selection([('male', 'Male'), ('female', 'Female'), ('others', 'Others')], string="Gender")
    phone = fields.Char(string="Phone Number")
    address = fields.Text(string="Address")
