"""
Telegram Bot Service Model
Provides XML-RPC callable methods for the bot to access Odoo data
"""
import logging
from odoo import models, api

_logger = logging.getLogger(__name__)


class TelegramBotService(models.AbstractModel):
    """Service model providing data access methods for Telegram bot via XML-RPC"""
    _name = "telegram.bot.service"
    _description = "Telegram Bot Service"
    
    @api.model
    def get_client_warehouse_sum(self):
        """Get sum of products in client warehouses"""
        from ..services.warehouse_queries import WarehouseQueries
        queries = WarehouseQueries(self.env)
        return queries.get_client_warehouse_sum()
    
    @api.model
    def get_own_warehouse_sum(self):
        """Get sum of products in own warehouses"""
        from ..services.warehouse_queries import WarehouseQueries
        queries = WarehouseQueries(self.env)
        return queries.get_own_warehouse_sum()
    
    @api.model
    def get_total_warehouse_sum(self):
        """Get total sum of products in all warehouses"""
        from ..services.warehouse_queries import WarehouseQueries
        queries = WarehouseQueries(self.env)
        return queries.get_total_warehouse_sum()
    
    @api.model
    def get_open_orders_sum(self):
        """Get sum of open orders"""
        from ..services.warehouse_queries import WarehouseQueries
        queries = WarehouseQueries(self.env)
        return queries.get_open_orders_sum()
    
    @api.model
    def get_open_orders_status(self, limit=10):
        """Get open orders status"""
        from ..services.warehouse_queries import WarehouseQueries
        queries = WarehouseQueries(self.env)
        return queries.get_open_orders_status(limit=limit)
    
    @api.model
    def get_overdue_payments_total(self):
        """Get total overdue payments"""
        from ..services.warehouse_queries import WarehouseQueries
        queries = WarehouseQueries(self.env)
        return queries.get_overdue_payments_total()
    
    @api.model
    def get_overdue_payments_by_client(self, limit=15):
        """Get overdue payments by client"""
        from ..services.warehouse_queries import WarehouseQueries
        queries = WarehouseQueries(self.env)
        return queries.get_overdue_payments_by_client(limit=limit)
    
    @api.model
    def get_upcoming_supplier_payments(self, limit=10):
        """Get upcoming supplier payments"""
        from ..services.warehouse_queries import WarehouseQueries
        queries = WarehouseQueries(self.env)
        return queries.get_upcoming_supplier_payments(limit=limit)
