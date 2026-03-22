{
    'name': 'Hospital Management system',
    'category': 'Hospital Management',
    'summary': 'An erp for Hospital Management system',
    "license": "LGPL-3",
    'version': '17.01.00',
    'author': 'Mahtab',
    'depends': ['base'],

    'data': [
        # 'security/ir.model.access.csv',
        # 'views/hospital_menu.xml',
        # 'views/patient_views.xml',
        'views/patient_views.xml',
        'views/hospital_menu.xml',

    ],

    'installable': True,
    'application': True,
    'sequence': 2

}
