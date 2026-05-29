import { patch } from "@web/core/utils/patch";
import { useState } from "@odoo/owl";
import { rpc } from "@web/core/network/rpc";
import { CameraPreviewOverlay } from "../camera_preview_overlay/camera_preview_overlay";

// Odoo 19 kiosk — exported as default { kioskAttendanceApp, createPublicKioskAttendance }
import PublicKioskModule from "@hr_attendance/public_kiosk/public_kiosk_app";

const { kioskAttendanceApp } = PublicKioskModule;

patch(kioskAttendanceApp, {
    components: {
        ...kioskAttendanceApp.components,
        CameraPreviewOverlay,
    },
});

patch(kioskAttendanceApp.prototype, {
    setup() {
        super.setup(...arguments);
        this.passkeyOverlay = useState({ visible: false });
    },

    openPasskeyOverlay() {
        this.passkeyOverlay.visible = true;
    },

    closePasskeyOverlay() {
        this.passkeyOverlay.visible = false;
    },

    async onPasskeySuccess(result) {
        this.passkeyOverlay.visible = false;
        // Fetch full employee data needed by the greetings screen
        const employeeData = await rpc("attendance_employee_data", {
            token: this.props.token,
            employee_id: result.employee_id,
        });
        if (employeeData && employeeData.employee_name) {
            this.employeeData = employeeData;
            this.switchDisplay("greet");
        } else {
            this.switchDisplay("main");
        }
    },
});
