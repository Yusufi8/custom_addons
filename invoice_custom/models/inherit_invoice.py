from odoo import fields, models


class AccountMove(models.Model):
    _inherit = 'account.move'

    # Not required at model level: account.move also holds vendor bills, payments
    # and journal entries, which never set this date. The invoice form makes it
    # required for posted customer invoices only (see inherit_invoice_views.xml).
    confirmed_by = fields.Date(
        string="Confirmed Date",
        tracking=True,
        copy=False,
        help="Date when the invoice was confirmed. Filled in with today's date "
             "when a customer invoice is posted, if it is still empty.",
    )

    def _post(self, soft=True):
        posted = super()._post(soft=soft)
        # Fill the date on posting (form, API or any other flow), so a posted
        # customer invoice never shows the required field empty.
        for move in posted.filtered(lambda m: m.move_type == 'out_invoice' and not m.confirmed_by):
            move.confirmed_by = fields.Date.context_today(move)
        return posted
