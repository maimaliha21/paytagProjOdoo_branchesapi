# -*- coding: utf-8 -*-
{
    'name': 'Branches API',
    'version': '18.0.1.0.0',
    'category': 'API',
    'summary': 'REST API for Kiosk Branches Configuration',
    'description': """
Branches API Addon
==================

This addon provides REST API endpoints to manage kiosk branches configuration.

Features:
- Get branches configuration
- Save branches configuration
- Manage multiple branches with individual settings

Usage:
- GET /api/branches/config - Get all branches and current branch
- POST /api/branches/config - Save branches configuration
    """,
    'author': 'Your Name',
    'website': 'https://www.odoo.com',
    'license': 'LGPL-3',
    'depends': [
        'base',
        'point_of_sale',   # <-- Needed so we can use point_of_sale.menu_point_config_product
    ],
    'data': [
        'security/ir.model.access.csv',
        'views/kiosk_branch_views.xml',
    ],
    'installable': True,
    'application': False,
    'auto_install': False,
}
