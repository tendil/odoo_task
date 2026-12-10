# Copyright 2026 Dmitry Meita
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from odoo import api, fields, models
from odoo.exceptions import UserError
from odoo.fields import Domain


def _prevent_used_value_deletion(records: models.Model, domain: Domain):
    """Check every company and archived BoM without disclosing document details.

    Args:
        records: Model containing references to the selected catalog values.
        domain: References that would prevent deletion.

    Raises:
        UserError: A document still uses one of the selected values.
    """
    if records.sudo().with_context(active_test=False).search_count(domain, limit=1):
        raise UserError(
            records.env._(
                "This value is used in bills of materials. Archive it instead."
            )
        )


class MrpStructureProduct(models.Model):
    _name = "mrp.structure.product"
    _description = "Product Group"
    _order = "name, id"

    name = fields.Char(required=True, translate=True)
    active = fields.Boolean(default=True)
    element_ids = fields.Many2many(
        "mrp.structure.element",
        "mrp_structure_product_element_rel",
        "product_id",
        "element_id",
        string="Structure Elements",
    )

    @api.constrains("element_ids")
    def _check_element_ids(self):
        """Reject element removals that would invalidate an assigned group."""
        invalid = Domain.OR(
            Domain("bom_id.structure_product_id", "=", group.id)
            & Domain("structure_id.product_ids", "not in", group.ids)
            for group in self
        )
        self.env["mrp.bom.line"]._check_catalog_domain(
            Domain("structure_id", "!=", False) & invalid
        )

    @api.ondelete(at_uninstall=False)
    def _unlink_except_used(self):
        """Offer archiving when a BoM references this group."""
        _prevent_used_value_deletion(
            self.env["mrp.bom"], Domain("structure_product_id", "in", self.ids)
        )


class MrpStructureElement(models.Model):
    _name = "mrp.structure.element"
    _description = "Structure Element"
    _order = "name, id"

    name = fields.Char(required=True, translate=True)
    active = fields.Boolean(default=True)
    product_ids = fields.Many2many(
        "mrp.structure.product",
        "mrp_structure_product_element_rel",
        "element_id",
        "product_id",
        string="Product Groups",
    )

    @api.constrains("product_ids")
    def _check_product_ids(self):
        """Reject group removals that would invalidate an assigned element."""
        invalid = Domain.OR(
            Domain("structure_id", "=", element.id)
            & Domain("bom_id.structure_product_id.element_ids", "not in", element.ids)
            for element in self
        )
        self.env["mrp.bom.line"]._check_catalog_domain(invalid)

    @api.ondelete(at_uninstall=False)
    def _unlink_except_used(self):
        """Offer archiving when a component references this element."""
        _prevent_used_value_deletion(
            self.env["mrp.bom.line"], Domain("structure_id", "in", self.ids)
        )
