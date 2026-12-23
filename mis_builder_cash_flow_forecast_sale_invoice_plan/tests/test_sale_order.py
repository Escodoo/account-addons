# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from datetime import date

from odoo import Command
from odoo.tests import tagged

from odoo.addons.base.tests.common import BaseCommon


@tagged("post_install", "-at_install")
class TestSaleOrderInvoicePlan(BaseCommon):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.company = cls.env.company
        cls.partner = cls.env["res.partner"].create({"name": "Invoice plan customer"})
        cls.product = cls.env["product.product"].create(
            {"name": "Invoice plan service", "type": "service"}
        )
        cls.due_date = date(2026, 12, 15)

    def _create_order(self, currency):
        pricelist = self.env["product.pricelist"].create(
            {"name": "Invoice plan pricelist", "currency_id": currency.id}
        )
        return self.env["sale.order"].create(
            {
                "partner_id": self.partner.id,
                "company_id": self.company.id,
                "pricelist_id": pricelist.id,
                "payment_term_id": False,
                "expected_date": self.due_date,
                "order_line": [
                    Command.create(
                        {
                            "product_id": self.product.id,
                            "product_uom_qty": 1,
                            "price_unit": 100.01,
                            "tax_id": [Command.clear()],
                        }
                    )
                ],
            }
        )

    def test_payment_terms_without_invoice_plan(self):
        order = self._create_order(self.company.currency_id)
        self.assertEqual(
            order._compute_payment_terms(self.due_date, 100.01, 100.01),
            [(self.due_date.isoformat(), 100.01, 100.01)],
        )

    def test_payment_terms_use_only_uninvoiced_installments(self):
        order = self._create_order(self.company.currency_id)
        order.payment_term_id = self.env.ref("account.account_payment_term_immediate")
        first, second = self.env["sale.invoice.plan"].create(
            [
                {"sale_id": order.id, "plan_date": date(2026, 12, 1), "percent": 50},
                {
                    "sale_id": order.id,
                    "installment": 2,
                    "plan_date": self.due_date,
                    "percent": 50,
                },
            ]
        )
        first.invoiced = True
        self.assertEqual(
            order._compute_payment_terms(self.due_date, 50.005, 50.005),
            [[self.due_date.isoformat(), 50.005, 50.005]],
        )
        second.invoiced = True
        self.assertEqual(order._compute_payment_terms(self.due_date, 0, 0), [])

    def test_payment_terms_convert_foreign_currency(self):
        currencies = self.env.ref("base.EUR") | self.env.ref("base.USD")
        currency = (currencies - self.company.currency_id)[0]
        currency.active = True
        self.env["res.currency.rate"].create(
            {
                "name": self.due_date,
                "currency_id": currency.id,
                "company_id": self.company.id,
                "company_rate": 2,
            }
        )
        order = self._create_order(currency)
        self.env["sale.invoice.plan"].create(
            {"sale_id": order.id, "plan_date": self.due_date, "percent": 50}
        )
        self.assertEqual(
            order._compute_payment_terms(self.due_date, 25, 50),
            [[self.due_date.isoformat(), 25.01, 50.01]],
        )
