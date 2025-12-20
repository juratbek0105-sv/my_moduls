{
    'name': 'Product Import from Excel',
    'version': '1.0',
    'category': 'Sales',
    'summary': 'Import products from Excel file',
    'description': """
        Professional Product Import Module
        ==================================
        Features:
        - Download standardized Excel template
        - Import Products, Variants, Categories, and Stock
        - Intelligent Case-Insensitive Matching (avoids duplicates)
        - Auto-capitalization of new Categories/Attributes
        - UI integration with Product List and Kanban views
    """,
    'depends': ['sale', 'stock', 'product'],
    'data': [
        'security/ir.model.access.csv',
        'wizard/product_import_wizard_view.xml',
        'views/product_views.xml',
    ],
    'installable': True,
    'application': False,
    'license': 'LGPL-3',
    'external_dependencies': {
        'python': ['openpyxl'],
    },
}
