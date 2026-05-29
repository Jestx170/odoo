import base64
import json
import logging
import urllib.error
import urllib.request

from odoo import fields, http
from odoo.http import request

_logger = logging.getLogger(__name__)


# Default points at the host machine where the FastAPI face-recognition
# server runs.  When Odoo runs inside Docker, host.docker.internal resolves
# to the host on Mac/Windows; on Linux the user should override this via
# the `hr_attendance_passkey.face_recognition_url` system parameter.
_DEFAULT_FACE_URL = 'http://host.docker.internal:8000'


def _face_service_url() -> str:
    return request.env['ir.config_parameter'].sudo().get_param(
        'hr_attendance_passkey.face_recognition_url',
        default=_DEFAULT_FACE_URL,
    ).rstrip('/')


class FaceRecognitionController(http.Controller):

    @http.route(
        '/attendance/face/recognize',
        type='jsonrpc', auth='public', methods=['POST'],
        csrf=False,
    )
    def face_recognize(self, snapshot, **kw):
        if not snapshot:
            return {'error': 'No snapshot provided.'}

        # Forward the snapshot to the FastAPI face-recognition service.
        payload = json.dumps({'image': snapshot}).encode()
        req = urllib.request.Request(
            f'{_face_service_url()}/recognize',
            data=payload,
            headers={'Content-Type': 'application/json'},
            method='POST',
        )
        try:
            with urllib.request.urlopen(req, timeout=15) as resp:
                body = json.loads(resp.read().decode())
        except urllib.error.HTTPError as exc:
            _logger.warning('Face service HTTP error: %s', exc)
            return {'error': f'Face service error: {exc.code}'}
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            _logger.warning('Face service unreachable: %s', exc)
            return {'error': 'Face recognition service is unreachable.'}
        except json.JSONDecodeError:
            return {'error': 'Face service returned invalid response.'}

        emp_id = body.get('emp_id')
        score = body.get('score', 0)

        if not emp_id:
            return {
                'status': 'unknown',
                'error': 'ไม่พบใบหน้าในระบบ',
                'score': score,
            }

        Employee = request.env['hr.employee'].sudo()
        employee = Employee.search([('face_emp_id', '=', emp_id)], limit=1)
        if not employee:
            return {
                'status': 'unknown',
                'error': f'พบใบหน้า ({body.get("name")}) แต่ยังไม่ผูกกับพนักงาน',
                'score': score,
            }

        # Decode the data-URI prefix once so the binary field stores plain b64.
        snapshot_b64 = snapshot
        if ',' in snapshot:
            try:
                _, snapshot_b64 = snapshot.split(',', 1)
            except ValueError:
                pass

        AttModel = request.env['hr.attendance'].sudo()
        open_att = AttModel.search(
            [('employee_id', '=', employee.id), ('check_out', '=', False)],
            limit=1,
        )
        now = fields.Datetime.now()

        if open_att:
            open_att.write({
                'check_out': now,
                'check_out_snapshot': snapshot_b64,
            })
            action = 'check_out'
        else:
            AttModel.create({
                'employee_id': employee.id,
                'check_in': now,
                'check_in_method': 'face',
                'check_in_snapshot': snapshot_b64,
            })
            action = 'check_in'

        return {
            'status': 'success',
            'action': action,
            'employee_id': employee.id,
            'employee_name': employee.name,
            'score': score,
        }
