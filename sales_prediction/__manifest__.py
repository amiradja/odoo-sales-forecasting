# -*- coding: utf-8 -*-
{
    'name': 'Prévision des Ventes & Réapprovisionnement',
    'version': '2.0',
    'summary': 'Prévision de la demande par produit, backtesting et aide au réapprovisionnement',
    'category': 'Sales',
    'depends': ['sale', 'stock'],
    'data': [
        'security/ir.model.access.csv',
        'views/sale_dashboard.xml',
    ],
    'installable': True,
    'application': False,
    'license': 'LGPL-3',
}
