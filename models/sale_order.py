# -*- coding: utf-8 -*-
from odoo import models, fields, api, _
from odoo.exceptions import ValidationError


class SaleOrder(models.Model):
    _inherit = 'sale.order'

    is_rental_order = fields.Boolean(string="Contrat de location", default=False)
    rental_start_date = fields.Datetime(string="Début de location")
    rental_end_date = fields.Datetime(string="Fin de location")
    rental_duration_days = fields.Integer(
        string="Durée (jours)",
        compute='_compute_rental_duration',
        store=True
    )
    rental_status = fields.Selection([
        ('draft', 'Brouillon'),
        ('reserved', 'Réservé'),
        ('picked_up', 'Matériel sorti'),
        ('returned', 'Restitué'),
        ('late', 'En retard'),
    ], string="Statut Location", default='draft', tracking=True)

    @api.depends('rental_start_date', 'rental_end_date')
    def _compute_rental_duration(self):
        for order in self:
            if order.rental_start_date and order.rental_end_date:
                delta = order.rental_end_date - order.rental_start_date
                # Au minimum 1 jour facturé si la date de fin est après le début
                days = delta.days + (1 if delta.seconds > 0 else 0)
                order.rental_duration_days = max(1, days)
            else:
                order.rental_duration_days = 0

    @api.constrains('rental_start_date', 'rental_end_date', 'is_rental_order')
    def _check_rental_dates(self):
        for order in self:
            if order.is_rental_order:
                if not order.rental_start_date or not order.rental_end_date:
                    raise ValidationError(_("Veuillez renseigner les dates de début et de fin de location."))
                if order.rental_end_date <= order.rental_start_date:
                    raise ValidationError(_("La date de fin de location doit être postérieure à la date de début."))

    def action_pickup_equipment(self):
        """Action bouton : le client récupère le matériel"""
        for order in self:
            order.rental_status = 'picked_up'
            for line in order.order_line.filtered(lambda l: l.product_id.is_rental):
                line.product_id.product_tmpl_id.rental_state = 'rented'

    def action_return_equipment(self):
        """Action bouton : le client restitue le matériel"""
        for order in self:
            order.rental_status = 'returned'
            for line in order.order_line.filtered(lambda l: l.product_id.is_rental):
                line.product_id.product_tmpl_id.rental_state = 'available'


    @api.model
    def _cron_check_late_rentals(self):
        """Tâche planifiée : détecte les locations dont la date de fin est dépassée"""
        now = fields.Datetime.now()
        late_orders = self.search([
            ('is_rental_order', '=', True),
            ('rental_status', '=', 'picked_up'),
            ('rental_end_date', '<', now),
        ])
        for order in late_orders:
            order.rental_status = 'late'
            order.message_post(
                body=_("⚠️ Attention : La date de retour prévue (%s) est dépassée. Le contrat est passé en statut 'En retard'.") % order.rental_end_date
            )

    @api.model
    def get_rental_dashboard_data(self):
        """Retourne les indicateurs clés pour le tableau de bord OWL"""
        active_count = self.search_count([
            ('is_rental_order', '=', True),
            ('rental_status', '=', 'picked_up'),
        ])
        late_count = self.search_count([
            ('is_rental_order', '=', True),
            ('rental_status', '=', 'late'),
        ])
        available_products = self.env['product.template'].search_count([
            ('is_rental', '=', True),
            ('rental_state', '=', 'available'),
        ])
        return {
            'active_count': active_count,
            'late_count': late_count,
            'available_products': available_products,
        }




class SaleOrderLine(models.Model):
    _inherit = 'sale.order.line'

    @api.onchange('product_id', 'order_id.rental_duration_days', 'order_id.is_rental_order')
    def _onchange_rental_product_price(self):
        if self.order_id.is_rental_order and self.product_id and self.product_id.is_rental:
            days = max(1, self.order_id.rental_duration_days)
            self.price_unit = self.product_id.rental_price_day * days
