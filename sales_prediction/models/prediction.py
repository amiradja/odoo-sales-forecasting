# -*- coding: utf-8 -*-
import math
from collections import defaultdict

from dateutil.relativedelta import relativedelta

from odoo import models, fields, api
from . import algorithms as algo

METHOD_LABELS = {
    'ma': 'Moyenne mobile (3 mois)',
    'ses': 'Lissage exponentiel',
    'lr': 'Régression linéaire',
}


class SalesPredictionWizard(models.TransientModel):
    _name = 'sales.prediction.wizard'
    _description = 'Assistant de prévision des ventes'

    months_history = fields.Integer(string="Mois d'historique", default=8)
    method = fields.Selection([
        ('auto', 'Automatique (meilleur backtest)'),
        ('ma', 'Moyenne mobile (3 mois)'),
        ('ses', 'Lissage exponentiel'),
        ('lr', 'Régression linéaire'),
    ], string="Méthode", default='auto', required=True)
    alpha = fields.Float(string="Alpha (lissage)", default=0.5)

    # ------------------------------------------------------------------
    # Calcul principal
    # ------------------------------------------------------------------
    def action_compute(self):
        self.ensure_one()
        first_of_month = fields.Date.today().replace(day=1)
        months = [first_of_month - relativedelta(months=i)
                  for i in range(self.months_history, 0, -1)]
        start = fields.Datetime.to_datetime(months[0])
        end = fields.Datetime.to_datetime(first_of_month)

        lines = self.env['sale.order.line'].search([
            ('order_id.state', 'in', ('sale', 'done')),
            ('order_id.date_order', '>=', start),
            ('order_id.date_order', '<', end),
            ('order_id.company_id', '=', self.env.company.id),
            ('product_id.type', '=', 'product'),
        ])

        # Agrégation : produit -> (année, mois) -> quantité
        buckets = defaultdict(lambda: defaultdict(float))
        for line in lines:
            d = line.order_id.date_order
            buckets[line.product_id][(d.year, d.month)] += line.product_uom_qty

        Forecast = self.env['sales.forecast']
        Forecast.search([('company_id', '=', self.env.company.id)]).unlink()

        vals_list = []
        for product, by_month in buckets.items():
            series = [by_month.get((m.year, m.month), 0.0) for m in months]
            vals_list.append(self._build_vals(product, series))
        Forecast.create(vals_list)

        return {
            'type': 'ir.actions.act_window',
            'name': 'Résultats de la prévision',
            'res_model': 'sales.forecast',
            'view_mode': 'tree,form',
            'domain': [('company_id', '=', self.env.company.id)],
        }

    def _build_vals(self, product, series):
        funcs = {
            'ma': lambda s: algo.moving_average(s, 3),
            'ses': lambda s: algo.exp_smoothing(s, self.alpha),
            'lr': algo.linear_regression,
        }
        candidates = funcs if self.method == 'auto' else {self.method: funcs[self.method]}

        best = None
        for key, func in candidates.items():
            mae, wape, detail = algo.backtest(series, func)
            if best is None or wape < best['wape']:
                best = {'key': key, 'func': func, 'mae': mae, 'wape': wape, 'detail': detail}

        forecast_qty = best['func'](series)
        safety = algo.safety_stock(series)
        virtual = product.virtual_available
        need = forecast_qty + safety - virtual
        suggested = math.ceil(need) if need > 0 else 0

        detail_txt = "\n".join(
            "Mois #%d : prévu %.1f / réel %.1f" % (t + 1, p, a)
            for t, p, a in best['detail']
        ) or "Historique insuffisant pour le backtest"

        return {
            'product_id': product.id,
            'history': ", ".join("%g" % q for q in series),
            'method': best['key'],
            'forecast_qty': round(forecast_qty, 2),
            'safety_stock': round(safety, 2),
            'virtual_qty': virtual,
            'suggested_qty': suggested,
            'mae': round(best['mae'], 2),
            'error_pct': round(best['wape'], 2),
            'backtest_detail': detail_txt,
            'decision': 'reorder' if suggested > 0 else 'ok',
        }

    # ------------------------------------------------------------------
    # Données de test (historique de ventes sur 8 mois)
    # ------------------------------------------------------------------
    def action_generate_demo_data(self):
        self.ensure_one()
        env = self.env
        if env['sale.order'].search_count([('client_order_ref', '=', 'SEED-DEMO')]):
            return {'type': 'ir.actions.client', 'tag': 'display_notification',
                    'params': {'title': 'Données de test',
                               'message': "Les données de test existent déjà.",
                               'type': 'warning'}}

        partner = env['res.partner'].create({'name': 'Client Démo Industrie'})
        specs = [
            # (nom, prix, stock initial, ventes mensuelles sur 8 mois)
            ('Pompe hydraulique P100', 450.0, 20, [10, 12, 11, 14, 15, 17, 16, 19]),
            ('Vérin pneumatique V20', 120.0, 150, [30, 28, 35, 33, 38, 36, 40, 42]),
            ('Capteur de position C5', 35.0, 400, [50, 55, 48, 60, 52, 58, 63, 57]),
        ]
        stock_loc = env['stock.warehouse'].search(
            [('company_id', '=', env.company.id)], limit=1).lot_stock_id

        products = []
        for name, price, stock, qtys in specs:
            prod = env['product.product'].create({
                'name': name, 'type': 'product',
                'list_price': price, 'standard_price': price * 0.6,
            })
            env['stock.quant']._update_available_quantity(prod, stock_loc, stock)
            products.append((prod, qtys))

        first_of_month = fields.Date.today().replace(day=1)
        n = 8
        for i in range(n):
            order_date = first_of_month - relativedelta(months=n - i) + relativedelta(days=14)
            order = env['sale.order'].create({
                'partner_id': partner.id,
                'client_order_ref': 'SEED-DEMO',
                'order_line': [(0, 0, {
                    'product_id': p.id,
                    'product_uom_qty': qtys[i],
                    'price_unit': p.list_price,
                }) for p, qtys in products],
            })
            # Raccourci pour les données de test : on évite la création de bons de
            # livraison (sinon le stock prévisionnel serait faussé) et on date la commande.
            order.write({'state': 'sale',
                         'date_order': fields.Datetime.to_datetime(order_date)})

        return {'type': 'ir.actions.client', 'tag': 'display_notification',
                'params': {'title': 'Données de test',
                           'message': "8 commandes confirmées créées (3 produits, 8 mois).",
                           'type': 'success'}}
