# models/instagram_post.py

from odoo import models, fields

class InstagramPost(models.Model):
    _name = 'instagram.post'
    _description = 'Instagram Post'

    account_id         = fields.Many2one('instagram.account', string='Account')
    instagram_media_id = fields.Char('Media ID')
    caption            = fields.Text('Caption')
    media_type         = fields.Char('Type')
    media_url          = fields.Char('Media URL')
    thumbnail_url      = fields.Char('Thumbnail')
    like_count         = fields.Integer('Likes')
    comments_count     = fields.Integer('Comments')
    timestamp          = fields.Datetime('Posted At')
    permalink          = fields.Char('Instagram Link')