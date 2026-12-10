# Copyright 2026 Dmitry Meita
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from odoo import api, fields, models
from odoo.exceptions import ValidationError
from odoo.fields import Domain


class MrpBomLine(models.Model):
    _inherit = "mrp.bom.line"

    structure_id = fields.Many2one("mrp.structure.element", ondelete="restrict")

    @api.constrains("bom_id", "structure_id")
    def _check_structure_id(self):
        """Validate assignments even when the original group has been archived."""
        for line in self.with_context(active_test=False).filtered("structure_id"):
            if line.structure_id not in line.bom_id.structure_product_id.element_ids:
                raise self._invalid_membership_error()

    @api.model
    def _check_catalog_domain(self, domain: Domain):
        """Find at most one invalid assignment across all companies."""
        if self.sudo().with_context(active_test=False).search_count(domain, limit=1):
            raise self._invalid_membership_error()

    def _invalid_membership_error(self) -> ValidationError:
        """Use one translated message for both catalog and component edits."""
        return ValidationError(
            self.env._("The structure element must belong to the BoM's product group.")
        )
