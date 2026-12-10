# Copyright 2026 Dmitry Meita
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from odoo import models
from odoo.exceptions import UserError


class MrpProduction(models.Model):
    _inherit = "mrp.production"

    def action_confirm(self) -> bool:
        """Check component completeness once per distinct BoM in the batch.

        Raises:
            UserError: A draft order uses a BoM with unassigned components.
        """
        boms = self.filtered(lambda mo: mo.state == "draft").bom_id.filtered(
            "use_structure"
        )
        if boms:
            missing = self.env["mrp.bom.line"]._read_group(
                [("bom_id", "in", boms.ids), ("structure_id", "=", False)],
                ["bom_id"],
                ["__count"],
                limit=1,
            )
            if missing:
                bom, count = missing[0]
                raise UserError(
                    self.env._(
                        "%(bom)s has %(count)s component lines without a structure.",
                        bom=bom.display_name,
                        count=count,
                    )
                )
        return super().action_confirm()
