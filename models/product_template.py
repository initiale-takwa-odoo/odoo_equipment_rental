# -*- coding: utf-8 -*-
from odoo import models, fields

class ProductTemplate(models.Model):
    _inherit = 'product.template'

    is_rental = fields.Boolean(string="Disponible à la location", default=False)
    rental_price_day = fields.Monetary(string="Tarif journalier", currency_field='currency_id')
    rental_deposit = fields.Monetary(string="Caution demandée", currency_field='currency_id')
    rental_state = fields.Selection([
        ('available', 'Disponible'),
        ('rented', 'En location'),
        ('maintenance', 'En maintenance'),
    ], string="Statut Location", default='available', tracking=True)
