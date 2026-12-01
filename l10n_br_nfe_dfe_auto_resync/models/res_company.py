# Copyright 2026 - TODAY, Escodoo
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from datetime import timedelta

from odoo import api, fields, models


class ResCompany(models.Model):
    _inherit = "res.company"

    nfe_dfe_auto_resync = fields.Boolean(
        default=False,
        string="Auto-resync NF-e Summaries",
        help=(
            "Periodically re-query SEFAZ by access key for NF-e DF-e "
            "documents still stuck as summary (resNFe), trying to upgrade "
            "them to complete (procNFe) documents."
        ),
    )

    nfe_dfe_resync_delay = fields.Integer(
        default=30,
        string="NF-e Resync Delay (minutes)",
        help=(
            "Minimum time a DF-e document must remain a summary-only "
            "before an automatic resync-by-access-key is attempted."
        ),
    )

    @api.model
    def _cron_nfe_dfe_resync_summaries(self):
        companies = self.search([("nfe_dfe_auto_resync", "=", True)])
        for company in companies:
            threshold = fields.Datetime.now() - timedelta(
                minutes=company.nfe_dfe_resync_delay
            )
            documents = self.env["l10n_br_fiscal_dfe.document"].search(
                [
                    ("company_id", "=", company.id),
                    ("fiscal_type", "=", "nfe"),
                    ("color_status", "=", "blue"),
                    ("create_date", "<=", threshold),
                ]
            )
            for document in documents:
                company.with_company(company).with_delay(
                    channel="root.dfe",
                    description=(
                        "DF-e (nfe): resync summary by access key "
                        f"({document.access_key})"
                    ),
                )._dfe_search_specific_document("nfe", access_key=document.access_key)
