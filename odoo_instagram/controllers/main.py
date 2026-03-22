from odoo import http
from odoo.http import request
import requests
import logging
from datetime import datetime, timedelta

_logger = logging.getLogger(__name__)


class InstagramController(http.Controller):

    @http.route('/instagram/callback', type='http', auth='user', csrf=False)
    def instagram_callback(self, code=None, state=None, error=None, **kwargs):

        if error:
            return request.redirect('/web?error=instagram_denied')

        if not code:
            return request.redirect('/web?error=no_code')

        _logger.info("=== NEW CODE RUNNING ===")

        app_id       = request.env['ir.config_parameter'].sudo().get_param('instagram.app_id')
        app_secret   = request.env['ir.config_parameter'].sudo().get_param('instagram.app_secret')
        redirect_uri = request.env['ir.config_parameter'].sudo().get_param('instagram.redirect_uri')

        _logger.info("App ID being used: %s", app_id)

        #  Exchange code for token (Instagram endpoint)
        token_response = requests.post(
            "https://api.instagram.com/oauth/access_token",
            data={
                'client_id'    : app_id,
                'client_secret': app_secret,
                'grant_type'   : 'authorization_code',
                'redirect_uri' : redirect_uri,
                'code'         : code,
            }
        )
        token_result = token_response.json()
        _logger.info("Token result: %s", token_result)

        if 'error_type' in token_result or 'error' in token_result:
            return request.redirect('/web?error=token_failed')

        short_token  = token_result.get('access_token')
        instagram_id = str(token_result.get('user_id'))

        #  Exchange for long-lived token
        long_response = requests.get(
            "https://graph.instagram.com/access_token",
            params={
                'grant_type'  : 'ig_exchange_token',
                'client_secret': app_secret,
                'access_token': short_token,
            }
        )
        long_result = long_response.json()
        _logger.info("Long token result: %s", long_result)
        long_token = long_result.get('access_token', short_token)

        # Get Instagram profile
        profile_response = requests.get(
            "https://graph.instagram.com/v19.0/me",
            params={
                'fields': 'id,username,name,followers_count,media_count',
                'access_token': long_token,
            }
        )
        profile_data = profile_response.json()
        _logger.info("Profile result: %s", profile_data)

        if 'error' in profile_data:
            return request.redirect('/web?error=profile_failed')

        username = profile_data.get('username', 'unknown')

        #  Save to database
        record_id     = int(state) if state and state.isdigit() else None
        account_model = request.env['instagram.account'].sudo()

        values = {
            'instagram_id'   : profile_data.get('id'),
            'username'       : username,
            'access_token'   : long_token,
            'is_connected'   : True,
            'state'          : 'connected',
            'token_expiry'   : datetime.now() + timedelta(days=60),
            'followers_count': profile_data.get('followers_count', 0),
        }

        if record_id:
            account = account_model.browse(record_id)
            account.write(values)
        else:
            values['name'] = f"@{username}"
            account = account_model.create(values)

        _logger.info("SUCCESS — Instagram @%s connected", username)

        return request.redirect(
            f'/web#id={account.id}&model=instagram.account&view_type=form'
        )