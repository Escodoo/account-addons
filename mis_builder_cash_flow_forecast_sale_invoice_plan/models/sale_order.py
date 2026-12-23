# Copyright 2022 - TODAY, Marcel Savegnago <marcel.savegnago@escodoo.com.br>
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).


from odoo import fields, models


class SaleOrder(models.Model):
    _inherit = "sale.order"

    def _compute_payment_terms(self, date, total_balance, total_amount_currency):
        """Use uninvoiced installments when the sales order has an invoice plan."""
        if not self.invoice_plan_ids:
            return super()._compute_payment_terms(
                date, total_balance, total_amount_currency
            )

        values = []
        for installment in self.invoice_plan_ids.filtered(
            lambda plan: not plan.invoiced
        ):
            amount = self.amount_total * (installment.percent / 100)
            if (
                self.currency_id
                and self.company_id
                and self.currency_id != self.company_id.currency_id
            ):
                amount = self.currency_id.round(amount)
            balance = self._compute_amount_uninvoiced_company_currency(amount)
            values.append(
                [fields.Date.to_string(installment.plan_date), balance, amount]
            )
        return values
