# Copyright 2026 - TODAY, Cristiano Mafra Junior <cristiano.mafra@escodoo.com.br>
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from odoo import api, models


class AccountMove(models.Model):
    _inherit = "account.move"

    @api.model
    def import_fiscal_document(
        self,
        fiscal_document,
        move_id=None,
        move_type="in_invoice",
    ):
        """Propagate the analytic distribution chosen in the import wizard
        (passed through the context) to every invoice line created from
        the fiscal document.

        The parent method builds a Form() and never exposes the created
        account.move.line records before move_form.save(), so the simplest
        way to apply a value shared by all lines is a follow-up write once
        the move and its lines exist.
        """
        move = super().import_fiscal_document(
            fiscal_document,
            move_id=move_id,
            move_type=move_type,
        )
        analytic_distribution = self.env.context.get(
            "import_wizard_analytic_distribution"
        )
        if analytic_distribution:
            self.env["account.move"].browse(move.id).invoice_line_ids.write(
                {"analytic_distribution": analytic_distribution}
            )
        return move
