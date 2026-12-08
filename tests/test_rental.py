# -*- coding: utf-8 -*-
from datetime import datetime, timedelta
from odoo.tests.common import TransactionCase
from odoo.exceptions import ValidationError


class TestEquipmentRental(TransactionCase):

    def setUp(self):
        super().setUp()
        self.partner = self.env['res.partner'].create({'name': 'Client Test Location'})
        self.product = self.env['product.template'].create({
            'name': 'Pelleteuse Mini 2T',
            'is_rental': True,
            'rental_price_day': 150.0,
            'rental_state': 'available',
        })

    def test_01_rental_duration_and_workflow(self):
        """Vérifie le calcul de durée et le cycle de vie sortie/retour du matériel"""
        start = datetime.now()
        end = start + timedelta(days=3)

        order = self.env['sale.order'].create({
            'partner_id': self.partner.id,
            'is_rental_order': True,
            'rental_start_date': start,
            'rental_end_date': end,
            'order_line': [(0, 0, {
                'product_id': self.product.product_variant_id.id,
                'product_uom_qty': 1,
                'price_unit': 450.0,
            })],
        })

        self.assertEqual(order.rental_duration_days, 3, "La durée doit être de 3 jours.")

        # Test sortie matériel
        order.action_pickup_equipment()
        self.assertEqual(order.rental_status, 'picked_up')
        self.assertEqual(self.product.rental_state, 'rented')

        # Test retour matériel
        order.action_return_equipment()
        self.assertEqual(order.rental_status, 'returned')
        self.assertEqual(self.product.rental_state, 'available')

    def test_02_invalid_rental_dates(self):
        """Vérifie qu'une date de fin antérieure au début bloque la création"""
        start = datetime.now()
        end = start - timedelta(days=1)

        with self.assertRaises(ValidationError):
            self.env['sale.order'].create({
                'partner_id': self.partner.id,
                'is_rental_order': True,
                'rental_start_date': start,
                'rental_end_date': end,
            })

from odoo.tests.common import HttpCase


class TestEquipmentRentalApi(HttpCase):

    def test_03_api_equipment_status(self):
        """Vérifie que l'endpoint API REST retourne bien le statut des équipements"""
        self.authenticate('admin', 'admin')
        response = self.url_open(
            '/api/rental/equipment/status',
            data='{"jsonrpc": "2.0", "params": {}}',
            headers={'Content-Type': 'application/json'}
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'"status": "success"', response.content)
