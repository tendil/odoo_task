# Copyright 2026 Dmytro Meita
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

{
    "name": "BoM Structure",
    "summary": "Group manufacturing components by reusable product structures",
    "version": "19.0.1.0.0",
    "category": "Manufacturing/Manufacturing",
    "author": "Dmitry Meita",
    "website": "https://github.com/tendil/odoo_task",
    "license": "AGPL-3",
    "depends": ["mrp"],
    "data": [
        "security/ir.model.access.csv",
        "views/structure_views.xml",
        "views/mrp_bom_views.xml",
    ],
    "demo": ["demo/structure_demo.xml"],
}
