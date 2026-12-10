# Copyright 2026 Dmitry Meita
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from odoo.exceptions import UserError, ValidationError
from odoo.fields import Command
from odoo.tests import Form, tagged

from .common import BomStructureCommon


@tagged("post_install", "-at_install")
class TestBomStructure(BomStructureCommon):
    """Check form edits, batch writes, imports and manufacturing orders."""

    def test_invalid_element_and_empty_line(self) -> None:
        line = self.bom.bom_line_ids
        self.bom.structure_product_id = self.other
        self.assertFalse(line.structure_id)
        with self.assertRaises(ValidationError):
            line.structure_id = self.element
        self.assertIn(line.product_id.display_name, self.bom.structure_warning)

    def test_type_change_and_required_group(self) -> None:
        self.bom.type = "phantom"
        self.assertFalse(self.bom.use_structure)
        self.assertFalse(self.bom.structure_product_id)
        self.assertFalse(self.bom.bom_line_ids.structure_id)
        self.bom.type = "normal"
        with self.assertRaises(ValidationError):
            self.bom.use_structure = True

    def test_form_discard_and_save(self) -> None:
        form = Form(self.bom)
        with self.assertLogs("odoo.tests.form.onchange", level="WARNING") as logs:
            form.structure_product_id = self.other
        self.assertEqual(len(logs.records), 1)
        self.assertFalse(form.bom_line_ids.edit(0).structure_id)
        self.assertEqual(self.bom.bom_line_ids.structure_id, self.element)
        form = Form(self.bom)
        with self.assertLogs("odoo.tests.form.onchange", level="WARNING") as logs:
            form.use_structure = False
        self.assertEqual(len(logs.records), 1)
        form.save()
        self.assertFalse(self.bom.bom_line_ids.structure_id)
        form = Form(self.bom)
        form.structure_product_id = self.group
        self.assertTrue(form.use_structure)
        form.save()

    def test_confirmation_requires_complete_bom(self) -> None:
        product = self.bom.product_tmpl_id.product_variant_id
        mo = self.env["mrp.production"].create(
            {
                "product_id": product.id,
                "bom_id": self.bom.id,
            }
        )
        self.bom.bom_line_ids.structure_id = False
        with self.assertRaises(UserError) as error:
            mo.action_confirm()
        self.assertIn(self.bom.display_name, str(error.exception))
        self.assertIn("1 component lines", str(error.exception))
        self.bom.bom_line_ids.structure_id = self.element
        mo.action_confirm()
        self.assertNotEqual(mo.state, "draft")

    def test_import_validates_structure_membership(self) -> None:
        fields = [
            "product_tmpl_id",
            "structure_product_id",
            "bom_line_ids/product_id",
            "bom_line_ids/structure_id",
        ]
        values = [["Test Structure Assembly", "Chair", "Test Structure Frame", "Metal"]]
        model = self.env["mrp.bom"]
        imported = model.load(fields, values)
        self.assertTrue(imported["ids"], imported["messages"])
        bom = model.browse(imported["ids"])
        self.assertEqual(bom.bom_line_ids.structure_id, self.element)
        values[0][1] = "Desk"
        rejected = model.load(fields, values)
        self.assertFalse(rejected["ids"])
        self.assertTrue(
            any("must belong" in msg["message"] for msg in rejected["messages"]),
            rejected["messages"],
        )

    def test_replace_group_and_assign_new_element_in_one_write(self) -> None:
        self.other.element_ids = [Command.link(self.element.id)]
        line = self.bom.bom_line_ids
        self.bom.write(
            {
                "structure_product_id": self.other.id,
                "bom_line_ids": [
                    Command.update(line.id, {"structure_id": self.element.id})
                ],
            }
        )
        self.assertEqual(line.structure_id, self.element)
        self.bom.structure_product_id = self.group
        self.assertFalse(line.structure_id)

    def test_batch_write_preserves_assignments_on_unchanged_boms(self) -> None:
        """Replacing a group in bulk clears only the BoMs whose group changed."""
        self.other.element_ids = [Command.link(self.element.id)]
        other = self.bom.copy()
        other.structure_product_id = self.other
        other.bom_line_ids.structure_id = self.element
        (self.bom | other).write({"structure_product_id": self.group.id})
        self.assertEqual(self.bom.bom_line_ids.structure_id, self.element)
        self.assertFalse(other.bom_line_ids.structure_id)

    def test_writing_same_group_preserves_assignments(self) -> None:
        self.bom.write({"structure_product_id": self.group.id})
        self.assertEqual(self.bom.bom_line_ids.structure_id, self.element)

    def test_banner_numbers_only_missing_assignments(self) -> None:
        assigned = self.bom.bom_line_ids
        missing = self.env["mrp.bom.line"].create(
            {
                "bom_id": self.bom.id,
                "product_id": assigned.product_id.id,
                "sequence": assigned.sequence + 1,
            }
        )
        self.assertEqual(
            self.bom.structure_warning,
            f"Line 2: component {missing.product_id.display_name} has no structure.",
        )
        missing.structure_id = self.element
        self.assertFalse(self.bom.structure_warning)

    def test_group_defaults_in_batch_create(self) -> None:
        model = self.env["mrp.bom"].with_context(
            default_structure_product_id=self.group.id
        )
        vals = {"product_tmpl_id": self.bom.product_tmpl_id.id}
        structured, plain, kit = model.create(
            [vals, dict(vals, structure_product_id=False), dict(vals, type="phantom")]
        )
        self.assertTrue(structured.use_structure)
        self.assertEqual(structured.structure_product_id, self.group)
        for bom in (plain, kit):
            self.assertFalse(bom.use_structure)
            self.assertFalse(bom.structure_product_id)

    def test_explicit_disable_overrides_group_on_create_and_write(self) -> None:
        values = {"use_structure": False, "structure_product_id": self.group.id}
        bom = self.env["mrp.bom"].create(
            {"product_tmpl_id": self.bom.product_tmpl_id.id, **values}
        )
        self.bom.write(values)
        for record in (bom, self.bom):
            self.assertFalse(record.use_structure)
            self.assertFalse(record.structure_product_id)
        self.assertFalse(self.bom.bom_line_ids.structure_id)

    def test_unrelated_write_preserves_assignments_even_with_defaults(self) -> None:
        self.bom.with_context(default_structure_product_id=self.other.id).write(
            {"code": "Revised"}
        )
        self.assertEqual(self.bom.structure_product_id, self.group)
        self.assertEqual(self.bom.bom_line_ids.structure_id, self.element)

    def test_kit_onchange_warns_only_when_it_clears_assignments(self) -> None:
        form = self.bom.new(self.bom.copy_data()[0])
        form.type = "phantom"
        result = form._onchange_structure_mode()
        self.assertEqual(result["warning"]["type"], "notification")
        self.assertFalse(form.use_structure)
        self.assertFalse(form.structure_product_id)
        self.assertFalse(form.bom_line_ids.structure_id)
        self.assertIsNone(form._onchange_structure_mode())

    def test_unstructured_bom_does_not_block_confirmation(self) -> None:
        self.bom.use_structure = False
        self.assertFalse(self.bom.structure_warning)
        order = self.env["mrp.production"].create(
            {
                "product_id": self.bom.product_tmpl_id.product_variant_id.id,
                "bom_id": self.bom.id,
            }
        )
        order.action_confirm()
        self.assertNotEqual(order.state, "draft")
