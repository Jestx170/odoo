FROM odoo:19.0
USER root
RUN pip install --break-system-packages --ignore-installed webauthn
USER odoo
