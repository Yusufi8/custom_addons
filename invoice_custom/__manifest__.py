{
    'name': 'Invoice Custom',
    'version': '1.1',
    'depends': ['account'],
    'author': 'Yusuf Khan',
    'license': 'LGPL-3',
    'category': 'Accounting',
    'description': 'Customizations for Invoices',
    'data': [
        'security/ir.model.access.csv',
        'views/inherit_invoice_views.xml',

    ],
    'installable': True,
    'auto_install': False,
    'application': False,
    'sequence':
        -11,
}