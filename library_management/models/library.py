from odoo import api, fields, models

class library(models.Model):
    _name = 'library.books'
    _description = 'Library Books'

    name = fields.Char(string='Title',required=True)
    author = fields.Char(string='Author')
    isbn = fields.Char(string='ISBN')
    available = fields.Char(string='Available',default=True)