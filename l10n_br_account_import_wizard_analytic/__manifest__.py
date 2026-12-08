# Copyright 2026 - TODAY, Cristiano Mafra Junior <cristiano.mafra@escodoo.com.br>
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

{
    "name": "L10n Br Account Import Wizard Analytic",
    "summary": """
        Add an analytic distribution (cost center) field to the NF-e /
        fiscal document import wizard, applied to every invoice line
        created from the import""",
    "version": "16.0.1.0.0",
    "license": "AGPL-3",
    "author": "Cristiano, Escodoo",
    "website": "https://github.com/Escodoo/account-addons",
    "depends": ["l10n_br_account"],
    "data": [
        "wizards/document_import_wizard_view.xml",
    ],
}
