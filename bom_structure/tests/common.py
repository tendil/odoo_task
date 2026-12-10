# Copyright 2026 Dmitry Meita
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from odoo.fields import Command
from odoo.tests import TransactionCase


class BomStructureCommon(TransactionCase):
    """Provide a structured BoM and two groups independent of demo data."""

    @classmethod
    def setUpClass(cls) -> None:
        super().setUpClass()
        cls.env = cls.env(context=dict(cls.env.context, tracking_disable=True))
        cls.element = cls.env["mrp.structure.element"].create({"name": "Metal"})
        cls.group, cls.other = cls.env["mrp.structure.product"].create(
            [
                {"name": "Chair", "element_ids": [Command.link(cls.element.id)]},
                {"name": "Desk"},
            ]
        )
        product, part = cls.env["product.product"].create(
            [{"name": "Test Structure Assembly"}, {"name": "Test Structure Frame"}]
        )
        cls.bom = cls.env["mrp.bom"].create(
            {
                "product_tmpl_id": product.product_tmpl_id.id,
                "structure_product_id": cls.group.id,
                "bom_line_ids": [
                    Command.create(
                        {"product_id": part.id, "structure_id": cls.element.id}
                    )
                ],
            }
        )
