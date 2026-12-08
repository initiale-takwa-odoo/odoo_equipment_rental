# -*- coding: utf-8 -*-
{
    'name': 'Gestion de Location de Matériel & Flotte',
    'version': '19.0.1.0.0',
    'category': 'Sales/Rental',
    'summary': 'Location de matériel intégrée aux ventes, stocks, facturation avec dashboard OWL et API',
    'author': 'Takwa Freelance',
    'license': 'LGPL-3',
    'depends': [
        'base',
        'sale_management',
        'stock',
        'account',
        'mail',
    ],
    'data': [
        'security/rental_security.xml',
        'data/rental_cron.xml',
        'views/product_views.xml',
        'views/sale_order_views.xml',
        'views/rental_menus.xml',
        #'views/rental_dashboard_views.xml',
    ],
    'assets': {
        'web.assets_backend': [
            'odoo_equipment_rental/static/src/js/rental_dashboard.js',
            'odoo_equipment_rental/static/src/xml/rental_dashboard.xml',
        ],
    },
    'application': True,
    'installable': True,
}
