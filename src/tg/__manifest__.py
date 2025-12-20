{
    "name": "Telegram Bot - Warehouse & Finance",
    "version": "2.0",
    "summary": "Telegram bot integration - provides data access via XML-RPC",
    "description": """
        Telegram Bot Integration for Odoo
        
        This module provides data models and XML-RPC accessible methods
        for the Telegram bot to access warehouse and financial information.
        
        The bot runs independently outside this module and communicates
        via Odoo's external API (XML-RPC).
    """,
    "depends": ["base", "stock", "sale", "purchase", "account"],
    "data": [
        "data/system_parameters.xml",
        "security/ir.model.access.csv",
        "views/bot_user_views.xml",
    ],
    "installable": True,
    "application": False,
}
