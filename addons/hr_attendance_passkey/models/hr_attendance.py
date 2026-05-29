from odoo import models, fields


class HrAttendance(models.Model):
    _inherit = 'hr.attendance'

    check_in_snapshot = fields.Binary(
        string='Check-in Snapshot',
        attachment=True,
        help='JPEG facial snapshot captured at check-in via Passkey kiosk.',
    )
    check_out_snapshot = fields.Binary(
        string='Check-out Snapshot',
        attachment=True,
        help='JPEG facial snapshot captured at check-out via Passkey kiosk.',
    )
    check_in_method = fields.Selection(
        selection=[
            ('manual', 'Manual'),
            ('passkey', 'Passkey'),
            ('face', 'Face Scan'),
            ('rfid', 'RFID'),
        ],
        string='Check-in Method',
        default='manual',
        readonly=True,
    )
