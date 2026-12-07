from odoo import _, models
from odoo.exceptions import UserError


class AccountMove(models.Model):
    _inherit = "account.move"

    def _fyscalys_deduction_lines(self):
        """Lignes qui déduisent des acomptes déjà facturés (facture finale d'une commande)."""
        if self._is_downpayment():
            return self.env["account.move.line"]
        return self.invoice_line_ids.filtered(lambda l: l.display_type == "product" and l.is_downpayment)

    def _fyscalys_product_lines(self):
        return super()._fyscalys_product_lines() - self._fyscalys_deduction_lines()

    def _fyscalys_items(self, lines, to_cdf):
        """Facture de solde : chaque ligne au prorata du reste à facturer de son groupe DGI.

        Odoo déduit les acomptes par des lignes négatives, une par taxe ; la DGI n'accepte pas de lignes
        négatives et attend des lignes « au prorata du reste à facturer ». Le prix de chaque ligne d'un groupe
        est réduit dans la proportion déduite pour ce groupe : les totaux de la DGI sont ceux d'Odoo.
        """
        items = super()._fyscalys_items(lines, to_cdf)
        deductions = self._fyscalys_deduction_lines()
        if not deductions:
            return items
        cdf = self.company_currency_id
        deducted = {}
        for line in deductions:
            group = line.fyscalys_dgi_group_id.code
            if not group:
                raise UserError(_("Déduction d'acompte « %s » : sa taxe n'a pas de groupe DGI.", line.name))
            ttc = any(t.price_include for t in line.tax_ids)
            if self.currency_id == cdf:
                amount = abs(line.price_total if ttc else line.price_subtotal)
            else:
                amount = abs(line.price_total) / self.invoice_currency_rate if ttc else abs(line.balance)
            deducted[group] = deducted.get(group, 0.0) + amount
        base = {}
        for item in items:
            base[item["taxGroup"]] = base.get(item["taxGroup"], 0.0) + item["price"] * item["quantity"]
        for group, amount in deducted.items():
            if not base.get(group):
                raise UserError(_("Déduction d'acompte au groupe DGI %s sans ligne de ce groupe à facturer.", group))
            if amount > base[group] + 0.005:
                raise UserError(_("Les acomptes déduits au groupe DGI %s dépassent le montant facturé.", group))
        for item in items:
            group = item["taxGroup"]
            if group not in deducted:
                continue
            factor = (base[group] - deducted[group]) / base[group]
            item["price"] = round(item["price"] * factor, 6)
            if "originalPrice" in item:
                item["originalPrice"] = round(item["originalPrice"] * factor, 6)
                item["priceModification"] = round(item["originalPrice"] - item["price"], 6)
            if item.get("taxSpecificAmount"):
                item["taxSpecificAmount"] = round(item["taxSpecificAmount"] * factor, 2)
        return [item for item in items if item["price"] > 0]

    def _fyscalys_precheck(self, check_outlet=True):
        super()._fyscalys_precheck(check_outlet=check_outlet)
        for move in self.filtered(lambda m: m._fyscalys_is_down_payment()):
            move._fyscalys_check_down_payment()

    def _fyscalys_check_down_payment(self):
        """Un acompte ne dépasse pas le reste à facturer de la commande (exigence DGI, comme les applications)."""
        self.ensure_one()
        orders = self.invoice_line_ids.sale_line_ids.order_id
        if not orders:
            return
        others = orders.invoice_ids.filtered(
            lambda m: m != self and m.state == "posted" and m.move_type in ("out_invoice", "out_refund"))
        invoiced = sum(m.amount_total * (-1 if m.move_type == "out_refund" else 1) for m in others)
        remaining = sum(orders.mapped("amount_total")) - invoiced
        if self.amount_total > remaining + 0.005:
            raise UserError(_("L'acompte (%(amount)s) dépasse le reste à facturer de la commande (%(remaining)s).",
                              amount=self.currency_id.format(self.amount_total),
                              remaining=self.currency_id.format(max(remaining, 0.0))))
