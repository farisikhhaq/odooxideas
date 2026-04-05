from odoo import models, fields, api
import pandas as pd

class StockQuant(models.Model):
    _inherit = 'stock.quant'

    def action_export_tesis(self):
        # Ambil data
        quants = self.search([])
        data = [{'Produk': q.product_id.name, 'Stok': q.inventory_quantity_auto_apply} for q in quants]
        
        # Olah Pandas
        df = pd.DataFrame(data)
        
        print("\n" + "!"*30)
        print("PANDAS RUNNING SUCCESSFULLY!")
        print(df.head())
        print("!"*30 + "\n")
        
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': 'Berhasil!',
                'message': 'Data Pandas sudah muncul di terminal Docker.',
                'type': 'success',
                'sticky': False,
            }
        }
