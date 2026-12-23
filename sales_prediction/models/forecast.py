# -*- coding: utf-8 -*-
from odoo import models, fields


class SalesForecast(models.Model):
    """Résultat persistant de la prévision, une ligne par produit."""
    _name = 'sales.forecast'
    _description = 'Prévision des ventes par produit'
    _order = 'decision, product_id'

    company_id = fields.Many2one('res.company', required=True,
                                 default=lambda self: self.env.company)
    product_id = fields.Many2one('product.product', string="Produit", required=True)
    history = fields.Char(string="Historique mensuel (qté)")
    method = fields.Selection([
        ('ma', 'Moyenne mobile (3 mois)'),
        ('ses', 'Lissage exponentiel'),
        ('lr', 'Régression linéaire'),
    ], string="Méthode retenue")
    forecast_qty = fields.Float(string="Prévision mois prochain")
    safety_stock = fields.Float(string="Stock de sécurité")
    virtual_qty = fields.Float(string="Stock prévisionnel")
    suggested_qty = fields.Float(string="Qté à approvisionner")
    mae = fields.Float(string="MAE (unités)")
    error_pct = fields.Float(string="Erreur backtest (%)")
    backtest_detail = fields.Text(string="Détail du backtest")
    decision = fields.Selection([
        ('reorder', 'Réapprovisionner'),
        ('ok', 'Stock suffisant'),
    ], string="Décision")
