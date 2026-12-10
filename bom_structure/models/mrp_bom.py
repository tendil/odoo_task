# Copyright 2026 Dmitry Meita
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from __future__ import annotations

from typing import Any

from odoo import api, fields, models
from odoo.exceptions import ValidationError

OnchangeWarning = dict[str, dict[str, str]]


class MrpBom(models.Model):
    _inherit = "mrp.bom"

    use_structure = fields.Boolean(string="Structure")
    structure_product_id = fields.Many2one(
        "mrp.structure.product", string="Product Group", ondelete="restrict"
    )
    structure_warning = fields.Text(compute="_compute_structure_warning")

    @api.depends_context("lang")
    @api.depends(
        "use_structure",
        "bom_line_ids.product_id.display_name",
        "bom_line_ids.structure_id",
        "bom_line_ids.sequence",
    )
    def _compute_structure_warning(self):
        """Number incomplete components in the order shown on the form."""
        for bom in self:
            if not bom.use_structure:
                bom.structure_warning = False
                continue
            bom.structure_warning = "\n".join(
                self.env._(
                    "Line %(number)s: component %(component)s has no structure.",
                    number=number,
                    component=line.product_id.display_name,
                )
                for number, line in enumerate(bom.bom_line_ids, 1)
                if line.product_id and not line.structure_id
            )

    def _clear_structure_lines(self) -> OnchangeWarning | None:
        """Clear assignments on the unsaved form.

        Returns:
            A notification only when the operation removed a value.
        """
        assigned = self.bom_line_ids.filtered("structure_id")
        if not assigned:
            return None
        for line in assigned:
            line.structure_id = False
        return {
            "warning": {
                "type": "notification",
                "title": self.env._("Structure"),
                "message": self.env._(
                    "Values in the Structure column were cleared. "
                    "Click Discard to restore them."
                ),
            }
        }

    @api.onchange("structure_product_id")
    def _onchange_structure_product_id(self) -> OnchangeWarning | None:
        """Reset all assignments, including elements shared by both groups."""
        if self.structure_product_id and self.type == "normal":
            self.use_structure = True
        return self._clear_structure_lines()

    @api.onchange("use_structure", "type")
    def _onchange_structure_mode(self) -> OnchangeWarning | None:
        """Clear hidden values when the structure is switched off."""
        if self.type != "normal":
            self.use_structure = False
        if self.use_structure:
            return None
        self.structure_product_id = False
        return self._clear_structure_lines()

    @api.model
    def _prepare_structure_vals(
        self, vals: dict[str, Any], defaults: dict[str, Any] | None = None
    ) -> dict[str, Any]:
        """Use create defaults for decisions while preserving partial writes."""
        effective = defaults | vals if defaults else vals
        if (
            effective.get("type", "normal") != "normal"
            or vals.get("use_structure") is False
        ):
            return dict(vals, use_structure=False, structure_product_id=False)
        if effective.get("structure_product_id"):
            return dict(vals, use_structure=True)
        return vals

    def _clear_changed_group_assignments(self, vals: dict[str, Any]):
        """Clear old assignments before incoming component commands run."""
        if "structure_product_id" not in vals:
            return
        changed = self.filtered(
            lambda bom: bom.structure_product_id.id != vals["structure_product_id"]
        )
        if changed:
            self.env["mrp.bom.line"].search(
                [("bom_id", "in", changed.ids), ("structure_id", "!=", False)]
            ).write({"structure_id": False})

    @api.model_create_multi
    def create(self, vals_list: list[dict[str, Any]]) -> MrpBom:
        defaults = self.default_get(["type", "structure_product_id"])
        return super().create(
            [self._prepare_structure_vals(vals, defaults) for vals in vals_list]
        )

    def write(self, vals: dict[str, Any]) -> bool:
        vals = self._prepare_structure_vals(vals)
        self._clear_changed_group_assignments(vals)
        return super().write(vals)

    @api.constrains("type", "use_structure", "structure_product_id")
    def _check_structure_header(self):
        """Reject inconsistent headers from forms, imports and RPC."""
        for bom in self:
            if bom.use_structure != bool(bom.structure_product_id) or (
                bom.use_structure and bom.type != "normal"
            ):
                raise ValidationError(
                    self.env._(
                        "Select a product group for a structured manufacturing BoM."
                    )
                )
