# Copyright 2026 - TODAY, Cristiano Mafra Junior <cristiano.mafra@escodoo.com.br>
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from odoo import fields, models


class DocumentImportWizard(models.TransientModel):
    _inherit = "l10n_br_fiscal.document.import.wizard"

    analytic_distribution = fields.Json(string="Centro de Custo")
    analytic_precision = fields.Integer(
        store=False,
        default=lambda self: self.env["decimal.precision"].precision_get(
            "Percentage Analytic"
        ),
    )

    def action_import_and_open_move(self):
        return super(
            DocumentImportWizard,
            self.with_context(
                import_wizard_analytic_distribution=self.analytic_distribution
            ),
        ).action_import_and_open_move()
