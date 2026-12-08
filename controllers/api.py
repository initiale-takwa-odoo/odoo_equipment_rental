# -*- coding: utf-8 -*-
from odoo import http
from odoo.http import request


class RentalRestApi(http.Controller):

    @http.route('/api/rental/equipment/status', type='json', auth='user', methods=['POST'], csrf=False)
    def get_equipment_status(self, **kwargs):
        """Endpoint API : retourne l'état en temps réel du parc de matériel louable"""
        products = request.env['product.template'].search([('is_rental', '=', True)])
        data = [
            {
                'id': p.id,
                'name': p.name,
                'rental_price_day': p.rental_price_day,
                'rental_state': p.rental_state,
            }
            for p in products
        ]
        return {
            'status': 'success',
            'count': len(data),
            'equipments': data,
        }

    @http.route('/api/rental/return/<int:order_id>', type='json', auth='user', methods=['POST'], csrf=False)
    def api_return_equipment(self, order_id, **kwargs):
        """Endpoint API : valide le retour matériel d'un contrat depuis un terminal mobile"""
        order = request.env['sale.order'].browse(order_id)
        if not order.exists() or not order.is_rental_order:
            return {'status': 'error', 'message': 'Contrat de location introuvable.'}

        if order.rental_status not in ('picked_up', 'late'):
            return {'status': 'error', 'message': f"Action impossible : statut actuel '{order.rental_status}'."}

        order.action_return_equipment()
        return {
            'status': 'success',
            'message': f"Matériel restitué pour le contrat {order.name}.",
            'new_rental_status': order.rental_status,
        }
