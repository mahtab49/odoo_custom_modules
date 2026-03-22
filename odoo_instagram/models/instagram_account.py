import requests

from odoo import fields, models
import urllib.parse
import logging

_logger = logging.getLogger(__name__)


class library(models.Model):
    _name = 'instagram.account'
    _description = 'Instagram Account'

    name = fields.Char(
        string="Account Name",
        required=True,
        default="My Instagram Account"
    )

    instagram_id = fields.Char(
        string="Instagram Business ID",
        readonly=True
    )

    username = fields.Char(
        string="Instagram Username",
        readonly=True
    )

    page_id = fields.Char(
        string="Facebook Page ID",
        readonly=True
    )

    page_name = fields.Char(
        string="Facebook Page Name",
        readonly=True
    )

    access_token = fields.Text(
        string="Access Token",
        readonly=True
    )

    token_expiry = fields.Datetime(
        string="Token Expiry",
        readonly=True
    )

    is_connected = fields.Boolean(
        string="Connected",
        default=False,
        readonly=True
    )

    profile_picture = fields.Char(
        string="Profile Picture URL",
        readonly=True
    )

    followers_count = fields.Integer(
        string="Followers",
        readonly=True
    )

    state = fields.Selection([
        ('disconnected', 'Not Connected'),
        ('connected', 'Connected'),
        ('error', 'Error'),
    ], default='disconnected', readonly=True)

    def action_connect_instagram(self):
        app_id = self.env['ir.config_parameter'].sudo().get_param('instagram.app_id')
        redirect_uri = self.env['ir.config_parameter'].sudo().get_param('instagram.redirect_uri')

        params = {
            'client_id': app_id,
            'redirect_uri': redirect_uri,
            'scope': 'instagram_business_basic,instagram_business_content_publish',
            'response_type': 'code',
            'state': str(self.id),
        }

        oauth_url = "https://api.instagram.com/oauth/authorize?" + urllib.parse.urlencode(params)

        _logger.info("Redirecting to Instagram OAuth: %s", oauth_url)

        return {
            'type': 'ir.actions.act_url',
            'url': oauth_url,
            'target': 'self',
        }

        # ── Disconnect Button

    def action_disconnect(self):
        """
        Clears the token and marks account as disconnected.
        """
        self.write({
            'access_token': False,
            'instagram_id': False,
            'username': False,
            'page_id': False,
            'is_connected': False,
            'state': 'disconnected',
            'followers_count': 0,
        })

        _logger.info("Instagram account disconnected.")

    def action_fetch_posts(self):
        """
        Fetch posts from Instagram and save to Odoo
        """
        token = self.access_token
        ig_id = self.instagram_id

        url = f"https://graph.instagram.com/v19.0/{ig_id}/media"

        params = {
            'fields': 'id,caption,media_type,media_url,thumbnail_url,timestamp,like_count,comments_count,permalink',
            'access_token': token,
        }

        response = requests.get(url, params=params)
        data = response.json()

        _logger.info("Posts response: %s", data)

        posts = data.get('data', [])

        for post in posts:
            existing = self.env['instagram.post'].search([
                ('instagram_media_id', '=', post.get('id'))
            ], limit=1)

            values = {
                'account_id': self.id,
                'instagram_media_id': post.get('id'),
                'caption': post.get('caption', ''),
                'media_type': post.get('media_type'),
                'media_url': post.get('media_url'),
                'thumbnail_url': post.get('thumbnail_url'),
                'like_count': post.get('like_count', 0),
                'comments_count': post.get('comments_count', 0),
                'permalink': post.get('permalink'),
            }

            if existing:
                existing.write(values)
            else:
                self.env['instagram.post'].create(values)

        return {
            'type': 'ir.actions.act_window',
            'name': 'Instagram Posts',
            'res_model': 'instagram.post',
            'view_mode': 'list,form',
            'domain': [('account_id', '=', self.id),]
        }

    def action_publish_post(self, image_url, caption):
        """
        Publish a photo to Instagram
        Step 1 — Create media container
        Step 2 — Publish the container
        """
        token = self.access_token
        ig_id = self.instagram_id

        # ── STEP 1: Create media container ───────────────────
        container_response = requests.post(
            f"https://graph.instagram.com/v19.0/{ig_id}/media",
            data={
                'image_url': image_url,
                'caption': caption,
                'access_token': token,
            }
        )
        container_data = container_response.json()
        _logger.info("Container response: %s", container_data)

        if 'error' in container_data:
            raise ValueError(f"Failed to create container: {container_data['error']}")

        container_id = container_data.get('id')

        # ── STEP 2: Publish the container ────────────────────
        publish_response = requests.post(
            f"https://graph.instagram.com/v19.0/{ig_id}/media_publish",
            data={
                'creation_id': container_id,
                'access_token': token,
            }
        )
        publish_data = publish_response.json()
        _logger.info("Publish response: %s", publish_data)

        if 'error' in publish_data:
            raise ValueError(f"Failed to publish: {publish_data['error']}")

        _logger.info("Post published: %s", publish_data.get('id'))
        return publish_data.get('id')
