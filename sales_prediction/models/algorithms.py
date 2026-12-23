# -*- coding: utf-8 -*-
"""Algorithmes de prévision (Python pur, sans dépendance Odoo => testables seuls).

Chaque fonction reçoit une série mensuelle [q1, q2, ..., qn] (quantités vendues,
du plus ancien au plus récent) et renvoie la prévision du mois n+1.
"""
from statistics import pstdev


def moving_average(series, n=3):
    """Moyenne mobile simple sur les n derniers mois."""
    if not series:
        return 0.0
    window = series[-n:]
    return sum(window) / len(window)


def exp_smoothing(series, alpha=0.5):
    """Lissage exponentiel simple : S_t = alpha*x_t + (1-alpha)*S_(t-1)."""
    if not series:
        return 0.0
    s = series[0]
    for x in series[1:]:
        s = alpha * x + (1 - alpha) * s
    return s


def linear_regression(series):
    """Droite des moindres carrés y = a + b*t, évaluée en t = n (mois suivant)."""
    n = len(series)
    if n == 0:
        return 0.0
    if n == 1:
        return float(series[0])
    mean_x = (n - 1) / 2.0
    mean_y = sum(series) / n
    sxx = sum((x - mean_x) ** 2 for x in range(n))
    sxy = sum((x - mean_x) * (y - mean_y) for x, y in zip(range(n), series))
    b = sxy / sxx
    a = mean_y - b * mean_x
    return max(0.0, a + b * n)


def backtest(series, func, min_train=3):
    """Validation glissante : pour chaque mois t >= min_train, on prévoit x_t
    avec les données < t et on compare à la réalité.

    Retourne (mae, wape_pct, detail) où detail = [(index_mois, prévu, réel), ...]
    """
    detail = []
    for t in range(min_train, len(series)):
        detail.append((t, func(series[:t]), series[t]))
    if not detail:
        return 0.0, 0.0, detail
    abs_err = [abs(a - p) for _, p, a in detail]
    mae = sum(abs_err) / len(abs_err)
    total_actual = sum(a for _, _, a in detail)
    wape = (sum(abs_err) / total_actual * 100.0) if total_actual else 0.0
    return mae, wape, detail


def safety_stock(series, z=1.65):
    """Stock de sécurité = z * écart-type de la demande mensuelle (z=1.65 -> 95 %)."""
    if len(series) < 2:
        return 0.0
    return z * pstdev(series)
