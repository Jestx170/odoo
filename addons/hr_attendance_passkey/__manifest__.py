{
    'name': 'HR Attendance — Passkey & Facial Snapshot',
    'version': '19.0.1.0.0',
    'category': 'Human Resources/Attendances',
    'summary': 'Kiosk check-in via WebAuthn Passkey with facial snapshot capture',
    'author': 'Custom',
    'depends': ['hr_attendance'],
    'data': [
        'security/ir.model.access.csv',
        'views/hr_employee_views.xml',
        'views/hr_attendance_views.xml',
    ],
    'assets': {
        # Kiosk assets — loaded in the public kiosk bundle
        'hr_attendance.assets_public_attendance': [
            'hr_attendance_passkey/static/src/scss/passkey_kiosk.scss',
            'hr_attendance_passkey/static/src/js/services/webauthn_service.js',
            'hr_attendance_passkey/static/src/js/components/camera_preview_overlay/camera_preview_overlay.js',
            'hr_attendance_passkey/static/src/js/components/camera_preview_overlay/camera_preview_overlay.xml',
            'hr_attendance_passkey/static/src/js/components/passkey_kiosk_extension/passkey_kiosk_extension.js',
            'hr_attendance_passkey/static/src/js/components/passkey_kiosk_extension/passkey_kiosk_extension.xml',
        ],
        # Backend assets — registration wizard used from the Employee form
        'web.assets_backend': [
            'hr_attendance_passkey/static/src/js/services/webauthn_service.js',
            'hr_attendance_passkey/static/src/js/components/passkey_register_wizard/passkey_register_wizard.js',
            'hr_attendance_passkey/static/src/js/components/passkey_register_wizard/passkey_register_wizard.xml',
        ],
    },
    # py_webauthn (imported as 'webauthn') must be installed in the Odoo
    # virtualenv before using Passkey features.  The dependency check is
    # intentionally omitted here so the module can be installed first;
    # the controller returns a clear error if the package is missing.
    'license': 'LGPL-3',
    'installable': True,
    'auto_install': False,
    'application': False,
}
