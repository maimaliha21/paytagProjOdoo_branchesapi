# -*- coding: utf-8 -*-

from odoo import http
from odoo.http import request, Response
import json
import logging

_logger = logging.getLogger(__name__)

class BranchesAPI(http.Controller):
    
    def _cors_headers(self):
        """CORS headers to allow Flutter Web app to access the API"""
        return {
            'Access-Control-Allow-Origin': '*',
            'Access-Control-Allow-Methods': 'GET, POST, OPTIONS',
            'Access-Control-Allow-Headers': 'Content-Type',
        }
    
    def _json_response(self, data, status=200):
        """Return JSON response with CORS headers"""
        return Response(
            json.dumps(data, ensure_ascii=False),
            content_type='application/json; charset=utf-8',
            status=status,
            headers=self._cors_headers()
        )
    
    @http.route('/api/branches/config', type='http', auth='public', methods=['GET', 'OPTIONS'], csrf=False)
    def get_branches_config(self, **kwargs):
        """Get branches configuration from database"""
        # Handle CORS preflight
        if request.httprequest.method == 'OPTIONS':
            return Response(status=200, headers=self._cors_headers())
        
        try:
            # Query all branches from database with sudo() for public access
            Branch = request.env['kiosk.branch'].sudo()
            branches = Branch.search([])
            
            # Create default branch if none exists
            if not branches:
                default_branch = Branch.create({
                    'name': 'Branch 1',
                    'branch_id': 'branch1',
                    'is_current': True,
                    'printer_name': 'POS-80C',
                    'printer_url': 'ws://localhost:5087/ws/print',
                    'paytag_api_ip': '100.71.134.105',
                    'odoo_url': 'http://localhost:19169',
                    'payment_engine_url': 'http://172.20.10.4:8080/SPICy',
                    'settings_password': 'admin',
                })
                default_branch.set_settings_dict(default_branch.get_settings_dict())
                branches = [default_branch]
            
            # Get shared password from first branch (all branches share the same password)
            shared_password = None
            if branches:
                shared_password = branches[0].settings_password
            
            # Build branches list
            branches_list = []
            current_branch_id = None
            
            for branch in branches:
                # Get settings dictionary
                settings = branch.get_settings_dict()
                
                # Ensure all branches use the same shared password
                if shared_password:
                    settings['settingsPassword'] = shared_password
                
                branches_list.append({
                    "id": branch.branch_id,
                    "name": branch.name,
                    "settings": settings
                })
                
                # Find current branch
                if branch.is_current:
                    current_branch_id = branch.branch_id
            
            # If no current branch set, use first one if available
            if not current_branch_id and branches_list:
                current_branch_id = branches_list[0]['id']
            
            config_data = {
                "branches": branches_list,
                "currentBranch": current_branch_id or ""
            }
            
            # Return in format expected by Flutter app
            response_data = {
                "success": True,
                "data": config_data
            }
            
            return self._json_response(response_data)
            
        except Exception as e:
            _logger.error(f'Error in get_branches_config: {e}', exc_info=True)
            return self._json_response({
                "success": False,
                "message": str(e)
            }, status=500)
    
    @http.route('/api/branches/config', type='http', auth='public', methods=['POST', 'OPTIONS'], csrf=False)
    def save_branches_config(self, **kwargs):
        """Save branches configuration to database"""
        # Handle CORS preflight
        if request.httprequest.method == 'OPTIONS':
            return Response(status=200, headers=self._cors_headers())
        
        try:
            # Get JSON data from request
            data = json.loads(request.httprequest.data.decode('utf-8'))
            config = data.get('config', {})
            
            if not config:
                return self._json_response({
                    "success": False,
                    "message": "No config data provided"
                }, status=400)
            
            Branch = request.env['kiosk.branch'].sudo()
            branches_list = config.get('branches', [])
            current_branch_id = config.get('currentBranch', '')
            
            # Extract shared password from any branch (prefer current branch)
            # All branches will use the same password
            shared_password = None
            
            # First, try to get password from current branch
            for branch_data in branches_list:
                if branch_data.get('id') == current_branch_id:
                    settings = branch_data.get('settings', {})
                    shared_password = settings.get('settingsPassword')
                    if shared_password:
                        break
            
            # If not found in current branch, get from first branch with password
            if not shared_password:
                for branch_data in branches_list:
                    settings = branch_data.get('settings', {})
                    shared_password = settings.get('settingsPassword')
                    if shared_password:
                        break
            
            # If still no password, try to get from existing branches in database
            if not shared_password:
                existing_branches = Branch.search([])
                if existing_branches:
                    shared_password = existing_branches[0].settings_password
            
            # Update or create branches - all with the same password
            for branch_data in branches_list:
                branch_id = branch_data.get('id')
                branch_name = branch_data.get('name', '')
                settings = branch_data.get('settings', {})
                
                if not branch_id:
                    continue
                
                # Apply shared password to all branches
                if shared_password:
                    settings['settingsPassword'] = shared_password
                
                # Search for existing branch
                existing_branch = Branch.search([('branch_id', '=', branch_id)], limit=1)
                
                if existing_branch:
                    # Update existing branch
                    existing_branch.write({
                        'name': branch_name,
                        'is_current': (branch_id == current_branch_id),
                    })
                    existing_branch.set_settings_dict(settings)
                else:
                    # Create new branch
                    new_branch = Branch.create({
                        'branch_id': branch_id,
                        'name': branch_name,
                        'is_current': (branch_id == current_branch_id),
                    })
                    new_branch.set_settings_dict(settings)
            
            # Unset current flag for all other branches
            if current_branch_id:
                Branch.search([('branch_id', '!=', current_branch_id)]).write({'is_current': False})
            
            # Delete branches that are not in the list
            saved_branch_ids = [b.get('id') for b in branches_list if b.get('id')]
            if saved_branch_ids:
                Branch.search([('branch_id', 'not in', saved_branch_ids)]).unlink()
            
            return self._json_response({
                "success": True,
                "message": "Branches config saved successfully"
            })
            
        except json.JSONDecodeError:
            return self._json_response({
                "success": False,
                "message": "Invalid JSON in request body"
            }, status=400)
        except Exception as e:
            _logger.error(f'Error in save_branches_config: {e}', exc_info=True)
            return self._json_response({
                "success": False,
                "message": str(e)
            }, status=500)
