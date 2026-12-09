# Copyright 2026 - TODAY, Cristiano Mafra Junior <cristiano.mafra@escodoo.com.br>
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from unittest import mock

from odoo import fields
from odoo.tests.common import tagged

from odoo.addons.l10n_br_account.tests.common import AccountMoveBRCommon


@tagged("post_install", "-at_install")
class TestDocumentImportWizardAnalytic(AccountMoveBRCommon):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.analytic_plan = cls.env["account.analytic.plan"].create(
            {"name": "Test Analytic Plan"}
        )
        cls.cost_center = cls.env["account.analytic.account"].create(
            {"name": "Test Cost Center", "plan_id": cls.analytic_plan.id}
        )
        cls.analytic_distribution = {str(cls.cost_center.id): 100.0}

        cls.fiscal_document_to_import = cls.env["l10n_br_fiscal.document"].create(
            {
                "fiscal_operation_id": cls.env.ref("l10n_br_fiscal.fo_compras").id,
                "document_type_id": cls.env.ref("l10n_br_fiscal.document_55").id,
                "document_serie": "1",
                "document_number": "4952",
                "document_date": fields.Date.from_string("2026-08-17"),
                "issuer": "partner",
                "partner_id": cls.partner_a.id,
                "fiscal_operation_type": "in",
            }
        )
        cls.env["l10n_br_fiscal.document.line"].create(
            {
                "document_id": cls.fiscal_document_to_import.id,
                "name": "Purchase Test",
                "product_id": cls.product_a.id,
                "fiscal_operation_type": "in",
                "fiscal_operation_id": cls.env.ref("l10n_br_fiscal.fo_compras").id,
                "fiscal_operation_line_id": cls.env.ref(
                    "l10n_br_fiscal.fo_compras_compras"
                ).id,
            }
        )
        cls.env.user.groups_id |= cls.env.ref("l10n_br_fiscal.group_manager")
        cls.env.user.groups_id |= cls.env.ref("account.group_account_invoice")

    def test_import_fiscal_document_applies_analytic_distribution(self):
        move_form = (
            self.env["account.move"]
            .sudo()
            .with_context(
                import_wizard_analytic_distribution=self.analytic_distribution
            )
            .import_fiscal_document(
                self.fiscal_document_to_import, move_type="in_invoice"
            )
        )
        move = self.env["account.move"].sudo().browse(move_form.id)

        self.assertTrue(move.invoice_line_ids)
        for line in move.invoice_line_ids:
            self.assertEqual(line.analytic_distribution, self.analytic_distribution)

    def test_import_fiscal_document_without_analytic_distribution_keeps_it_empty(self):
        move_form = (
            self.env["account.move"]
            .sudo()
            .import_fiscal_document(
                self.fiscal_document_to_import, move_type="in_invoice"
            )
        )
        move = self.env["account.move"].sudo().browse(move_form.id)

        self.assertTrue(move.invoice_line_ids)
        for line in move.invoice_line_ids:
            self.assertFalse(line.analytic_distribution)

    def test_wizard_forwards_analytic_distribution_through_context(self):
        """The wizard must call the parent action with the chosen
        analytic distribution available in the context, since that is how
        AccountMove.import_fiscal_document() picks it up."""
        wizard = self.env["l10n_br_fiscal.document.import.wizard"].create(
            {"analytic_distribution": self.analytic_distribution}
        )
        base_action = (
            "odoo.addons.l10n_br_account.wizards.document_import_wizard."
            "DocumentImportWizard.action_import_and_open_move"
        )
        with mock.patch(base_action, autospec=True) as mocked_action:
            wizard.action_import_and_open_move()

        self.assertEqual(mocked_action.call_count, 1)
        called_self = mocked_action.call_args[0][0]
        self.assertEqual(
            called_self.env.context.get("import_wizard_analytic_distribution"),
            self.analytic_distribution,
        )
