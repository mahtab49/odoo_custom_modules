# models/instagram_post_wizard.py

from odoo import models, fields
import logging

_logger = logging.getLogger(__name__)

class InstagramPostWizard(models.TransientModel):
    _name = 'instagram.post.wizard'
    _description = 'Publish Instagram Post'

    account_id = fields.Many2one(
        'instagram.account',
        string='Account',
        required=True
    )
    image_url  = fields.Char(
        string='Image URL',
        required=True,
        help='Must be a public image URL'
    )
    caption    = fields.Text(
        string='Caption',
        help='Write your post caption here'
    )

    def action_publish(self):
        self.account_id.action_publish_post(
            image_url=self.image_url,
            caption=self.caption or '',
        )
        return {
            'type'  : 'ir.actions.client',
            'tag'   : 'display_notification',
            'params': {
                'title'  : 'Success',
                'message': 'Post published to Instagram!',
                'type'   : 'success',
            }
        }