import base64
import io
from odoo import models, fields, api


class StockQuant(models.Model):
    _inherit = 'stock.quant'

    def action_export_tesis(self):
        """Ekspor data inventaris ke file Excel dan unduh filenya."""
        import xlsxwriter

        # Ambil semua data stock quant dengan kuantitas lebih dari 0
        quants = self.search([('quantity', '>', 0)])

        # Buat file Excel di dalam memori
        output = io.BytesIO()
        workbook = xlsxwriter.Workbook(output, {'in_memory': True})
        worksheet = workbook.add_worksheet('Laporan Inventaris')

        # ===== GAYA (STYLES) =====
        title_format = workbook.add_format({
            'bold': True, 'font_size': 16, 'align': 'center',
            'valign': 'vcenter', 'font_color': '#FFFFFF',
            'bg_color': '#2E86C1', 'border': 1,
        })
        header_format = workbook.add_format({
            'bold': True, 'font_size': 11, 'align': 'center',
            'valign': 'vcenter', 'bg_color': '#D5F5E3',
            'border': 1, 'text_wrap': True,
        })
        cell_format = workbook.add_format({
            'font_size': 10, 'border': 1, 'valign': 'vcenter',
        })
        number_format = workbook.add_format({
            'font_size': 10, 'border': 1, 'valign': 'vcenter',
            'num_format': '#,##0.00', 'align': 'right',
        })
        date_format = workbook.add_format({
            'font_size': 10, 'border': 1, 'valign': 'vcenter',
            'num_format': 'yyyy-mm-dd', 'align': 'center',
        })

        # ===== LEBAR KOLOM =====
        worksheet.set_column('A:A', 5)   # No
        worksheet.set_column('B:B', 30)  # Produk
        worksheet.set_column('C:C', 20)  # Kategori
        worksheet.set_column('D:D', 25)  # Lokasi
        worksheet.set_column('E:E', 15)  # Stok
        worksheet.set_column('F:F', 12)  # Satuan
        worksheet.set_column('G:G', 15)  # Lot/Serial

        # ===== JUDUL =====
        worksheet.merge_range('A1:G1', 'LAPORAN INVENTARIS', title_format)
        worksheet.set_row(0, 35)

        # ===== Sub header =====
        info_format = workbook.add_format({'font_size': 10, 'italic': True})
        worksheet.write('A2', f'Tanggal Cetak: {fields.Date.today()}', info_format)
        worksheet.write('A3', f'Total Produk: {len(quants)}', info_format)

        # ===== HEADERS =====
        headers = ['No', 'Produk', 'Kategori', 'Lokasi', 'Stok', 'Satuan', 'Lot/Serial']
        row = 4
        for col, header in enumerate(headers):
            worksheet.write(row, col, header, header_format)

        # ===== DATA ROWS =====
        row = 5
        for idx, quant in enumerate(quants, 1):
            worksheet.write(row, 0, idx, cell_format)
            worksheet.write(row, 1, quant.product_id.display_name or '', cell_format)
            worksheet.write(row, 2, quant.product_id.categ_id.name or '', cell_format)
            worksheet.write(row, 3, quant.location_id.display_name or '', cell_format)
            worksheet.write(row, 4, quant.quantity or 0, number_format)
            worksheet.write(row, 5, quant.product_uom_id.name or '', cell_format)
            worksheet.write(row, 6, quant.lot_id.name or '-', cell_format)
            row += 1

        # ===== TOTAL ROW =====
        total_format = workbook.add_format({
            'bold': True, 'font_size': 11, 'border': 1,
            'bg_color': '#F9E79F', 'num_format': '#,##0.00',
        })
        worksheet.merge_range(row, 0, row, 3, 'TOTAL', workbook.add_format({
            'bold': True, 'font_size': 11, 'border': 1,
            'bg_color': '#F9E79F', 'align': 'right',
        }))
        worksheet.write(row, 4, sum(q.quantity for q in quants), total_format)
        worksheet.write(row, 5, '', total_format)
        worksheet.write(row, 6, '', total_format)

        workbook.close()
        output.seek(0)

        # Simpan sebagai lampiran dan kembalikan aksi unduhan
        file_data = base64.b64encode(output.read())
        filename = f'Laporan_Inventaris_{fields.Date.today()}.xlsx'

        attachment = self.env['ir.attachment'].create({
            'name': filename,
            'type': 'binary',
            'datas': file_data,
            'store_fname': filename,
            'mimetype': 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        })

        return {
            'type': 'ir.actions.act_url',
            'url': f'/web/content/{attachment.id}?download=true',
            'target': 'new',
        }

    def action_export_pdf(self):
        """Ekspor data inventaris ke PDF dengan semua data stock quant."""
        # Ambil semua quant dengan stok positif
        quants = self.search([('quantity', '>', 0)])
        if not quants:
            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': 'Tidak ada data',
                    'message': 'Tidak ada data inventaris untuk dicetak.',
                    'type': 'warning',
                    'sticky': False,
                }
            }
        return self.env.ref(
            'custom_inventory_report.action_report_inventory_tesis'
        ).report_action(quants)
