# -*- coding: utf-8 -*-
# from odoo import http


# class Xml-generator(http.Controller):
#     @http.route('/xml-generator/xml-generator', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/xml-generator/xml-generator/objects', auth='public')
#     def list(self, **kw):
#         return http.request.render('xml-generator.listing', {
#             'root': '/xml-generator/xml-generator',
#             'objects': http.request.env['xml-generator.xml-generator'].search([]),
#         })

#     @http.route('/xml-generator/xml-generator/objects/<model("xml-generator.xml-generator"):obj>', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('xml-generator.object', {
#             'object': obj
#         })

