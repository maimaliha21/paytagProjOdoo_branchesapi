# -*- coding: utf-8 -*-
from odoo import models, fields, api
import json
import logging

_logger = logging.getLogger(__name__)


class KioskBranch(models.Model):
    _name = 'kiosk.branch'
    _description = 'Kiosk Branch Configuration'
    _order = 'name'

    name = fields.Char(string='Branch Name', required=True)
    branch_id = fields.Char(string='Branch ID', required=True, index=True)
    is_current = fields.Boolean(string='Current Branch', default=False)

    # Settings as JSON field
    settings_json = fields.Text(string='Settings JSON')

    # Individual settings for easier access
    printer_name = fields.Char(string='Printer Name')
    printer_url = fields.Char(string='Printer URL')
    paytag_api_ip = fields.Char(string='Paytag API IP')
    odoo_url = fields.Char(string='Odoo URL')
    payment_engine_url = fields.Char(string='Payment Engine URL')
    settings_password = fields.Char(string='Settings Password')

    _sql_constraints = [
        ('branch_id_unique', 'unique(branch_id)', 'Branch ID must be unique!'),
    ]

    def get_settings_dict(self):
        """Convert settings to dictionary"""
        if self.settings_json:
            try:
                return json.loads(self.settings_json)
            except (json.JSONDecodeError, TypeError) as e:
                _logger.warning(f'Error parsing settings_json for branch {self.branch_id}: {e}')
        
        return {
            'printerName': self.printer_name or '',
            'printerUrl': self.printer_url or '',
            'paytagApiIp': self.paytag_api_ip or '',
            'odooUrl': self.odoo_url or '',
            'paymentEngineUrl': self.payment_engine_url or '',
            'settingsPassword': self.settings_password or '',
        }

    def set_settings_dict(self, settings_dict):
        """Set settings from dictionary"""
        if not settings_dict:
            settings_dict = {}
        
        self.settings_json = json.dumps(settings_dict)
        self.printer_name = settings_dict.get('printerName', '')
        self.printer_url = settings_dict.get('printerUrl', '')
        self.paytag_api_ip = settings_dict.get('paytagApiIp', '')
        self.odoo_url = settings_dict.get('odooUrl', '')
        self.payment_engine_url = settings_dict.get('paymentEngineUrl', '')
        self.settings_password = settings_dict.get('settingsPassword', '')

