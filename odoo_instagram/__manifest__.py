{
    'name': 'Instagram Integration',
    'version': '1.0',
    'category': 'Social Media',
    'summary': 'Connect Instagram Business Account via Meta OAuth',
    'description': 'Allows users to connect their Instagram Business account to Odoo using OAuth 2.0',
    'author': 'Mahtab',
    'depends': ['base', 'web'],
    'data': [

        'views\instagram_view.xml',

        'security\ir.model.access.csv'
    ],
    'installable': True,
    'application': True,
    'auto_install': False,
    'sequence': 3
}
