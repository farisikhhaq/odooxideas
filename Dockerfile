FROM odoo:19.0

USER root

# Install dependencies sistem
RUN apt-get update && apt-get install -y --no-install-recommends \
    python3-dev \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Tambahkan flag --default-timeout untuk mengatasi koneksi lambat
# --break-system-packages tetap wajib untuk Python 3.12+
RUN pip3 install --default-timeout=1000 \
    xlsxwriter pandas numpy \
    --break-system-packages

USER odoo
