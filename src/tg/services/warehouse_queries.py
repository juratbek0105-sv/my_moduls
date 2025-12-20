"""
Warehouse and Financial query helpers for Telegram bot
Provides functions to retrieve stock, order, and payment data from Odoo database
"""
import logging
from datetime import datetime, date
from typing import Dict, List, Any

_logger = logging.getLogger(__name__)


class WarehouseQueries:
    """Helper class for warehouse and financial queries"""
    
    def __init__(self, env):
        self.env = env
    
    # ========== WAREHOUSE STOCK ==========
    
    def get_client_warehouse_sum(self) -> Dict[str, Any]:
        """а) Sum of products in client warehouses"""
        try:
            quants = self.env["stock.quant"].search([
                ("location_id.usage", "=", "customer")
            ])
            # Calculate value: quantity * product cost
            total = sum(q.quantity * q.product_id.standard_price for q in quants)
            # Count unique products
            unique_products = len(set(quants.mapped('product_id.id')))
            
            return {
                'total_value': total,
                'product_count': unique_products,
            }
        except Exception as e:
            _logger.error(f"Error getting client warehouse sum: {e}")
            return {'error': str(e)}
    
    def get_own_warehouse_sum(self) -> Dict[str, Any]:
        """б) Sum of products in own warehouses"""
        try:
            quants = self.env["stock.quant"].search([
                ("location_id.usage", "=", "internal")
            ])
            # Calculate value: quantity * product cost
            total = sum(q.quantity * q.product_id.standard_price for q in quants)
            # Count unique products
            unique_products = len(set(quants.mapped('product_id.id')))
            
            return {
                'total_value': total,
                'product_count': unique_products,
            }
        except Exception as e:
            _logger.error(f"Error getting own warehouse sum: {e}")
            return {'error': str(e)}
    
    def get_total_warehouse_sum(self) -> Dict[str, Any]:
        """д) Total sum of products in all warehouses"""
        try:
            # Only include physical locations (internal + customer)
            # Exclude virtual, transit, production, and other non-physical locations
            quants = self.env["stock.quant"].search([
                ("location_id.usage", "in", ["internal", "customer"])
            ])
            # Calculate value: quantity * product cost
            total = sum(q.quantity * q.product_id.standard_price for q in quants)
            # Count unique products
            unique_products = len(set(quants.mapped('product_id.id')))
            
            return {
                'total_value': total,
                'product_count': unique_products,
            }
        except Exception as e:
            _logger.error(f"Error getting total warehouse sum: {e}")
            return {'error': str(e)}
    
    # ========== ORDERS ==========
    
    def get_open_orders_sum(self) -> Dict[str, Any]:
        """е) Sum in open orders minus paid amounts"""
        try:
            orders = self.env["sale.order"].search([
                ("state", "in", ["draft", "sent", "sale"])
            ])
            
            total_amount = sum(orders.mapped("amount_total"))
            
            # Calculate paid amount from invoices
            total_paid = 0
            for order in orders:
                # Get invoices related to this order
                invoices = order.invoice_ids.filtered(
                    lambda inv: inv.state == 'posted' and inv.move_type == 'out_invoice'
                )
                for invoice in invoices:
                    # Calculate paid amount for this invoice
                    if invoice.payment_state == 'paid':
                        total_paid += invoice.amount_total
                    elif invoice.payment_state == 'partial':
                        # For partial payments, calculate: total - residual
                        total_paid += (invoice.amount_total - invoice.amount_residual)
            
            unpaid_amount = total_amount - total_paid
            
            return {
                'total_amount': total_amount,
                'paid_amount': total_paid,
                'unpaid_amount': unpaid_amount,
                'order_count': len(orders),
            }
        except Exception as e:
            _logger.error(f"Error getting open orders sum: {e}")
            return {'error': str(e)}
    
    def get_open_orders_status(self, limit=10) -> List[Dict[str, Any]]:
        """к) Open order statuses with executor, planned delivery dates, delays"""
        try:
            orders = self.env["sale.order"].search([
                ("state", "in", ["draft", "sent", "sale"])
            ], limit=limit, order='date_order desc')
            
            result = []
            today = date.today()
            
            for order in orders:
                # Get delivery date - try multiple sources
                delivery_date = None
                date_source = None
                delay_days = 0
                
                # Priority 1: Commitment date (customer requested)
                if hasattr(order, 'commitment_date') and order.commitment_date:
                    delivery_date = order.commitment_date
                    date_source = "обещано"
                # Priority 2: Expected date from delivery orders
                elif hasattr(order, 'expected_date') and order.expected_date:
                    delivery_date = order.expected_date
                    date_source = "ожидается"
                # Priority 3: Use order date as fallback
                elif order.date_order:
                    delivery_date = order.date_order
                    date_source = "заказ"
                
                # Convert datetime to date if needed
                if delivery_date:
                    if isinstance(delivery_date, datetime):
                        delivery_date = delivery_date.date()
                    
                    # Calculate delay
                    if delivery_date < today:
                        delay_days = (today - delivery_date).days
                
                # Get executor (salesperson)
                executor = order.user_id.name if order.user_id else 'Не назначен'
                
                # Format delivery date string
                if delivery_date:
                    date_str = delivery_date.strftime('%d.%m.%Y')
                    if date_source:
                        date_str = f"{date_str} ({date_source})"
                else:
                    date_str = "Не указана"
                
                result.append({
                    'order_name': order.name,
                    'partner': order.partner_id.name,
                    'state': order.state,
                    'executor': executor,
                    'delivery_date': date_str,
                    'delay_days': delay_days,
                    'amount': order.amount_total,
                })
            
            return result
        except Exception as e:
            _logger.error(f"Error getting open orders status: {e}", exc_info=True)
            return []
    
    # ========== PAYMENTS ==========
    
    def get_overdue_payments_total(self) -> Dict[str, Any]:
        """ж) Total overdue client payments"""
        try:
            # Search for overdue invoices
            invoices = self.env["account.move"].search([
                ("move_type", "=", "out_invoice"),
                ("state", "=", "posted"),
                ("payment_state", "in", ["not_paid", "partial"]),
                ("invoice_date_due", "<", date.today())
            ])
            
            total_overdue = sum(invoices.mapped("amount_residual"))
            
            return {
                'total_overdue': total_overdue,
                'invoice_count': len(invoices),
            }
        except Exception as e:
            _logger.error(f"Error getting overdue payments total: {e}")
            return {'error': str(e)}
    
    def get_overdue_payments_by_client(self, limit=20) -> List[Dict[str, Any]]:
        """з) Overdue payments by each client with days overdue"""
        try:
            invoices = self.env["account.move"].search([
                ("move_type", "=", "out_invoice"),
                ("state", "=", "posted"),
                ("payment_state", "in", ["not_paid", "partial"]),
                ("invoice_date_due", "<", date.today())
            ], order='invoice_date_due asc')
            
            # Group by partner
            partner_data = {}
            today = date.today()
            
            for invoice in invoices:
                partner_id = invoice.partner_id.id
                partner_name = invoice.partner_id.name
                
                if partner_id not in partner_data:
                    partner_data[partner_id] = {
                        'partner_name': partner_name,
                        'total_overdue': 0,
                        'invoice_count': 0,
                        'max_days_overdue': 0,
                        'oldest_due_date': None,
                    }
                
                partner_data[partner_id]['total_overdue'] += invoice.amount_residual
                partner_data[partner_id]['invoice_count'] += 1
                
                # Calculate days overdue
                due_date = invoice.invoice_date_due
                if isinstance(due_date, datetime):
                    due_date = due_date.date()
                
                days_overdue = (today - due_date).days
                
                if days_overdue > partner_data[partner_id]['max_days_overdue']:
                    partner_data[partner_id]['max_days_overdue'] = days_overdue
                    partner_data[partner_id]['oldest_due_date'] = due_date.strftime('%d.%m.%Y')
            
            # Convert to list and sort by overdue amount
            result = list(partner_data.values())
            result.sort(key=lambda x: x['total_overdue'], reverse=True)
            
            return result[:limit]
        except Exception as e:
            _logger.error(f"Error getting overdue payments by client: {e}")
            return []
    
    def get_upcoming_supplier_payments(self, limit=10) -> List[Dict[str, Any]]:
        """и) Upcoming supplier payments with dates and amounts"""
        try:
            # Search for unpaid or partially paid vendor bills
            bills = self.env["account.move"].search([
                ("move_type", "=", "in_invoice"),
                ("state", "=", "posted"),
                ("payment_state", "in", ["not_paid", "partial"]),
                ("invoice_date_due", ">=", date.today())
            ], limit=limit, order='invoice_date_due asc')
            
            result = []
            
            for bill in bills:
                due_date = bill.invoice_date_due
                if isinstance(due_date, datetime):
                    due_date = due_date.date()
                
                result.append({
                    'bill_name': bill.name,
                    'supplier': bill.partner_id.name,
                    'due_date': due_date.strftime('%d.%m.%Y') if due_date else 'Не указана',
                    'amount_due': bill.amount_residual,
                    'total_amount': bill.amount_total,
                })
            
            return result
        except Exception as e:
            _logger.error(f"Error getting upcoming supplier payments: {e}")
            return []
