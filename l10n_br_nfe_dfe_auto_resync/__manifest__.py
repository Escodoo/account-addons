# Copyright 2026 - TODAY, Escodoo
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

{
    "name": "L10n Br NFe DFe Auto Resync",
    "summary": """
        Automatically resync NF-e DF-e summaries (resNFe) into complete
        documents (procNFe) by re-querying SEFAZ per access key""",
    "version": "16.0.1.0.0",
    "license": "AGPL-3",
    "author": "Cristiano, Escodoo",
    "website": "https://github.com/Escodoo/account-addons",
    "depends": ["l10n_br_nfe_dfe"],
    "data": [
        "data/ir_cron.xml",
        "data/queue_job_data.xml",
        "views/res_company_view.xml",
    ],
}
