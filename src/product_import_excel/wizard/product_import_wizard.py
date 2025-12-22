import base64, io, logging
from odoo import models, fields, api, _
from odoo.exceptions import UserError

_logger = logging.getLogger(__name__)

try:
    import openpyxl
    from openpyxl.utils import get_column_letter
except ImportError:
    openpyxl = None
    get_column_letter = None


class ProductImportWizard(models.TransientModel):
    _name = 'product.import.wizard'
    _description = 'Product Import Wizard'

    file = fields.Binary('Excel File', attachment=False)
    filename = fields.Char('Filename')
    update_existing = fields.Boolean('Update Existing Products', default=True)

    def action_download_template(self):
        if not openpyxl:
            raise UserError(_("Install required library: pip install openpyxl"))

        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Products"

        # Define headers
        headers = ['Name', 'Category', 'Cost', 'Attributes']
        
        # Add headers with bold font
        ws.append(headers)
        for cell in ws[1]:
            cell.font = openpyxl.styles.Font(bold=True)

        # Add sample data
        sample_data = ['Sample Product', 'All', 50.0, 'Color: Red; Size: L']
        ws.append(sample_data)

        # Adjust column widths
        for col_num, column_cells in enumerate(ws.columns, 1):
            length = max(len(str(cell.value) or "") for cell in column_cells)
            ws.column_dimensions[get_column_letter(col_num)].width = length + 5

        # Save to buffer
        output = io.BytesIO()
        wb.save(output)
        output.seek(0)
        file_content = base64.b64encode(output.read())
        output.close()

        # Create attachment
        attachment = self.env['ir.attachment'].create({
            'name': 'product_import_template.xlsx',
            'type': 'binary',
            'datas': file_content,
            'res_model': 'product.import.wizard',
            'res_id': self.id,
            'mimetype': 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        })

        return {
            'type': 'ir.actions.act_url',
            'url': '/web/content/%s?download=true' % attachment.id,
            'target': 'self',
        }

    def action_import(self):
        if not openpyxl:
            raise UserError(_("Install required library: pip install openpyxl"))

        if not self.file:
            raise UserError(_("Please upload an Excel file."))

        try:
            content = base64.b64decode(self.file)
            wb = openpyxl.load_workbook(io.BytesIO(content), data_only=True)
            sheet = wb.active
        except Exception as e:
            raise UserError(_("Error reading file: %s") % str(e))

        rows = list(sheet.iter_rows(values_only=True))
        if not rows:
            raise UserError(_("The file is empty"))

        headers = [str(h).lower().strip() if h else '' for h in rows[0]]
        hmap = {h: i for i, h in enumerate(headers) if h}

        if 'name' not in hmap:
            raise UserError(_("Missing required column: 'Name'"))

        stats = {'created': 0, 'updated': 0, 'skipped': 0, 'errors': []}

        for idx, row in enumerate(rows[1:], 2):
            try:
                result = self._process_row(row, hmap)
                stats[result] += 1
            except Exception as e:
                error_msg = f"Row {idx}: {str(e)}"
                stats['errors'].append(error_msg)
                _logger.error(error_msg)

        return self._show_summary(stats)

    def _process_row(self, row, hmap):
        def get(cols, d=False):
            cols = [cols] if isinstance(cols, str) else cols
            for c in cols:
                if c in hmap and hmap[c] < len(row):
                    v = row[hmap[c]]
                    if v not in (None, ''):
                        return v
            return d

        name = get('name')
        if not name:
            return 'skipped'

        # For Odoo 18: Use 'consu' type with is_storable=False to disable inventory tracking
        vals = {
            'name': str(name).strip(),
            'sale_ok': True,
            'purchase_ok': True,
            'type': 'consu',
            'is_storable': False,
        }



        cost = get(['cost', 'standard_price', 'purchase price'])
        if cost:
            try:
                vals['standard_price'] = float(cost)
            except:
                pass



        cat = get(['category', 'categ', 'product category'])
        if cat:
            category = self.env['product.category'].search([
                ('name', '=ilike', str(cat).strip())
            ], limit=1)
            if not category:
                category = self.env['product.category'].create({
                    'name': str(cat).strip().title()
                })
            vals['categ_id'] = category.id

        # Parse attributes
        attr_dict = {}
        attrs = get(['attributes', 'attrs', 'variants'])
        if attrs:
            for item in str(attrs).split(';'):
                if ':' in item:
                    k, v = item.split(':', 1)
                    attr_dict[k.strip()] = v.strip()

        # Search or create product
        P = self.env['product.template']
        product_tmpl = P.search([('name', '=', vals['name'])], limit=1)
        if product_tmpl:
            result = 'updated'
            if self.update_existing:
                product_tmpl.write(vals)
        else:
            result = 'created'
            product_tmpl = P.create(vals)

        variant_value_ids = []

        for attr_name, attr_val_name in attr_dict.items():
            # Get or create attribute
            attribute = self.env['product.attribute'].search([
                ('name', '=ilike', attr_name)
            ], limit=1)

            if not attribute:
                attribute = self.env['product.attribute'].create({
                    'name': attr_name.title()
                })

            # Get or create attribute value
            attr_value = self.env['product.attribute.value'].search([
                ('attribute_id', '=', attribute.id),
                ('name', '=ilike', attr_val_name)
            ], limit=1)

            if not attr_value:
                attr_value = self.env['product.attribute.value'].create({
                    'attribute_id': attribute.id,
                    'name': attr_val_name.title()
                })

            variant_value_ids.append(attr_value.id)

            # Update or create template attribute line
            ptal = self.env['product.template.attribute.line'].search([
                ('product_tmpl_id', '=', product_tmpl.id),
                ('attribute_id', '=', attribute.id)
            ], limit=1)

            if ptal:
                # Add value if not already present
                if attr_value.id not in ptal.value_ids.ids:
                    ptal.write({'value_ids': [(4, attr_value.id)]})
            else:
                # Create new attribute line
                self.env['product.template.attribute.line'].create({
                    'product_tmpl_id': product_tmpl.id,
                    'attribute_id': attribute.id,
                    'value_ids': [(6, 0, [attr_value.id])]
                })

        return result

    def _find_variant(self, product_tmpl, value_ids):
        """Find product variant matching the attribute values"""
        if not value_ids:
            return product_tmpl.product_variant_id

        # Search through variants to find exact match
        for variant in product_tmpl.product_variant_ids:
            variant_value_ids = variant.product_template_attribute_value_ids.mapped(
                'product_attribute_value_id'
            ).ids

            # Check if all specified values are in this variant
            if set(value_ids).issubset(set(variant_value_ids)):
                return variant

        # If no exact match found, return the first variant
        return product_tmpl.product_variant_ids[
            0] if product_tmpl.product_variant_ids else product_tmpl.product_variant_id



    def _show_summary(self, stats):
        # Build message with proper line breaks
        lines = [
            "Import Completed!",
            "",
            f"✓ Created: {stats['created']} products",
            f"✓ Updated: {stats['updated']} products",
            f"⊘ Skipped: {stats['skipped']} rows",
        ]

        if stats['errors']:
            lines.append("")
            lines.append(f"⚠ Errors ({len(stats['errors'])}):")
            for error in stats['errors'][:5]:
                lines.append(f"  • {error}")
            if len(stats['errors']) > 5:
                lines.append(f"  ... and {len(stats['errors']) - 5} more errors")

        # Join with newlines for proper display
        message = "\n".join(lines)

        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': _('Import Summary'),
                'message': message,
                'type': 'success' if not stats['errors'] else 'warning',
                'sticky': True,
                'next': {'type': 'ir.actions.act_window_close'},
            }
        }