"""
Telegram Bot User Model
Stores information about users who interact with the bot
"""
import logging
from odoo import models, fields, api

_logger = logging.getLogger(__name__)


class TelegramBotUser(models.Model):
    """Model to store Telegram bot users"""
    _name = "telegram.bot.user"
    _description = "Telegram Bot User"
    _rec_name = "name"
    
    chat_id = fields.Char(
        string="Chat ID",
        required=True,
        index=True,
        help="Telegram chat ID"
    )
    telegram_user_id = fields.Char(
        string="Telegram User ID",
        help="Telegram user ID"
    )
    odoo_user_id = fields.Many2one(
        'res.users',
        string="Odoo User",
        help="Link to Odoo user (optional)"
    )
    name = fields.Char(
        string="Name",
        required=True,
        help="User's name from Telegram"
    )
    username = fields.Char(
        string="Username",
        help="Telegram username"
    )
    is_active = fields.Boolean(
        string="Active",
        default=False,
        help="Enable/disable bot access for this user. Must be activated by admin."
    )
    is_authorized = fields.Boolean(
        string="Authorized",
        compute="_compute_is_authorized",
        help="Whether user is authorized to access bot data"
    )
    last_activity = fields.Datetime(
        string="Last Activity",
        help="Last interaction with the bot"
    )
    
    _sql_constraints = [
        ('chat_id_unique', 'UNIQUE(chat_id)', 'Chat ID must be unique!')
    ]
    
    @api.depends('is_active')
    def _compute_is_authorized(self):
        """Compute if user is authorized"""
        for record in self:
            record.is_authorized = record.is_active
    
    @api.model
    def register_or_update(self, chat_id, user_data):
        """
        Register or update a bot user
        
        Args:
            chat_id: Telegram chat ID
            user_data: Dictionary with user data (telegram_user_id, name, username)
            
        Returns:
            Dictionary with user info and authorization status
        """
        existing = self.search([('chat_id', '=', chat_id)], limit=1)
        
        values = {
            'chat_id': chat_id,
            'telegram_user_id': user_data.get('telegram_user_id'),
            'name': user_data.get('name', 'Unknown'),
            'username': user_data.get('username'),
            'last_activity': fields.Datetime.now(),
        }
        
        if existing:
            # Update existing user
            existing.write(values)
            _logger.info(f"Updated bot user: {chat_id} (authorized: {existing.is_active})")
            return {
                'user_id': existing.id,
                'is_authorized': existing.is_active,
                'name': existing.name,
            }
        else:
            # Create new user (not authorized by default)
            user = self.create(values)
            _logger.info(f"Registered new bot user: {chat_id} (waiting for authorization)")
            return {
                'user_id': user.id,
                'is_authorized': False,
                'name': user.name,
            }
    
    @api.model
    def check_authorization(self, chat_id):
        """
        Check if a user is authorized to access the bot
        
        Args:
            chat_id: Telegram chat ID
            
        Returns:
            Boolean indicating if user is authorized
        """
        user = self.search([('chat_id', '=', chat_id), ('is_active', '=', True)], limit=1)
        return bool(user)
    
    def toggle_active(self):
        """Toggle user active status"""
        for record in self:
            record.is_active = not record.is_active
            _logger.info(f"User {record.chat_id} {'activated' if record.is_active else 'deactivated'}")
