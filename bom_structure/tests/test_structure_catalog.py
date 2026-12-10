# Copyright 2026 Dmitry Meita
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from odoo.exceptions import AccessError, UserError, ValidationError
from odoo.fields import Command
from odoo.tests.common import new_test_user, tagged

from .common import BomStructureCommon


@tagged("post_install", "-at_install")
class TestStructureCatalog(BomStructureCommon):
    """Check catalog access, membership and historical references."""

    def test_invalid_membership_edits(self) -> None:
        with self.assertRaises(ValidationError):
            self.group.element_ids = [Command.unlink(self.element.id)]
        with self.assertRaises(ValidationError):
            self.element.product_ids = [Command.clear()]

    def test_delete_catalog_values_used_by_archived_bom(self) -> None:
        self.bom.active = False
        self.element.active = False
        for value in (self.group, self.element):
            with self.assertRaisesRegex(UserError, "Archive it instead"):
                value.unlink()
        self.other.unlink()
        self.assertFalse(self.other.exists())

    def test_manufacturing_user_has_read_only_catalog_access(self) -> None:
        user = new_test_user(
            self.env,
            login="structure.operator",
            groups="mrp.group_mrp_user",
            context={"no_reset_password": True},
        )
        element = self.element.with_user(user)
        self.assertEqual(element.name, "Metal")
        with self.assertRaises(AccessError):
            element.write({"name": "Changed"})
        with self.assertRaises(AccessError):
            self.group.with_user(user).unlink()

    def test_archive_keeps_membership_valid(self) -> None:
        """Archiving either catalog record must preserve valid historical links."""
        self.element.active = False
        self.group.active = False
        self.bom.bom_line_ids.write({"structure_id": self.element.id})
        self.group.element_ids = [Command.link(self.element.id)]
        self.element.product_ids = [Command.link(self.other.id)]
        self.assertEqual(self.bom.bom_line_ids.structure_id, self.element)
