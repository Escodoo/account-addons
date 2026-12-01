SEFAZ's NFe Distribution web service (``NFeDistribuicaoDFe``) is polled by
``l10n_br_nfe_dfe`` using the ``distNSU`` mode, which paginates through a
distribution-lot queue. It is common for SEFAZ to keep serving the resumo
(``resNFe``) for an NF-e in that queue for a while even after the recipient
has manifested interest, because the full document (``procNFe``) is attached
to the queue asynchronously.

A manual search by access key (``consChNFe``) does not depend on that queue:
it is a point query that returns the most complete document type SEFAZ
currently has for that key, which is typically already the full ``procNFe``.

This module adds a scheduled action that finds NF-e DF-e documents still
stuck as summary-only and automatically repeats the existing access-key
search for them, so they get promoted to complete documents without manual
intervention.
