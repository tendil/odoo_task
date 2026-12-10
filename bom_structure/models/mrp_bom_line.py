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
        """Serialize assignments with concurrent BoM and catalog changes."""
        assigned = self.filtered("structure_id")
        if not assigned:
            return
        boms = assigned.bom_id
        assigned.flush_recordset(["bom_id", "structure_id"])
        boms.flush_recordset(["structure_product_id"])
        # Under REPEATABLE READ a lock alone cannot invalidate a stale snapshot.
        # Touch the header and the exact membership rows used by the assignment.
        self.env.cr.execute(
            """
            WITH headers AS (
                UPDATE mrp_bom SET use_structure = use_structure
                 WHERE id = ANY(%s)
             RETURNING id, structure_product_id
            ), required_pairs AS (
                SELECT DISTINCT h.structure_product_id, l.structure_id
                  FROM mrp_bom_line l
                  JOIN headers h ON h.id = l.bom_id
                 WHERE l.id = ANY(%s)
            ), matched_pairs AS (
                UPDATE mrp_structure_product_element_rel r
                   SET element_id = r.element_id
                  FROM required_pairs p
                 WHERE r.product_id = p.structure_product_id
                   AND r.element_id = p.structure_id
             RETURNING 1
            )
            SELECT (SELECT count(*) FROM required_pairs)
                 = (SELECT count(*) FROM matched_pairs)
            """,
            [boms.ids, assigned.ids],
        )
        if not self.env.cr.fetchone()[0]:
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
