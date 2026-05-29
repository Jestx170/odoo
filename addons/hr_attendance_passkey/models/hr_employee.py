from odoo import models, fields


class HrEmployee(models.Model):
    _inherit = 'hr.employee'

    passkey_ids = fields.One2many(
        'hr.employee.passkey', 'employee_id',
        string='Registered Passkeys',
    )
    passkey_count = fields.Integer(
        compute='_compute_passkey_count', string='Passkeys',
    )
    face_emp_id = fields.Char(
        string='Face Recognition ID',
        copy=False,
        help='External ID in the face recognition service (embeddings.json key, '
             'e.g. "EMP001"). Used to map the recognised face back to this employee.',
    )

    def _compute_passkey_count(self):
        # _read_group is the Odoo 17+ API (read_group was removed in Odoo 17)
        groups = self.env['hr.employee.passkey']._read_group(
            domain=[('employee_id', 'in', self.ids), ('active', '=', True)],
            groupby=['employee_id'],
            aggregates=['__count'],
        )
        mapping = {employee.id: count for employee, count in groups}
        for rec in self:
            rec.passkey_count = mapping.get(rec.id, 0)

    def action_register_passkey(self):
        """Open the passkey registration wizard (client action handled in JS)."""
        self.ensure_one()
        return {
            'type': 'ir.actions.client',
            'tag': 'hr_attendance_passkey.register_passkey',
            'target': 'new',
            'context': {'employee_id': self.id, 'employee_name': self.name},
        }
