# BoM Structure

Group manufacturing BoM components by product structure. A group can serve several
products, and an element can belong to several groups.

## Install and test

Requires Odoo 19.0 Community or Enterprise. The only module dependency is `mrp`. Add the
directory containing `bom_structure` to `addons_path` in `odoo.conf`. Run the first
command on a fresh test database to load the Office Chair and Writing Desk demo groups.
The second command checks the upgrade.

```bash
./odoo-bin -c odoo.conf -d DB_NAME -i bom_structure --with-demo --test-tags /bom_structure --stop-after-init
./odoo-bin -c odoo.conf -d DB_NAME -u bom_structure --test-tags /bom_structure --stop-after-init
```

## Usage

1. Open **Manufacturing -> Configuration -> BoM Structure** to manage groups and
   elements. The catalog is shared across companies. Manufacturing users have read
   access. Manufacturing managers maintain the catalog.
2. On a manufacturing BoM, select **Product Group** to enable **Structure**. Each
   component can use any element in that group. Missing assignments appear in red. An
   incomplete BoM can be saved.
3. Changing the group, turning off Structure or switching away from the manufacturing
   type clears assignments. Use **Discard** before saving to restore them. Archive used
   catalog entries to keep historical assignments visible.
4. In the BoM list, select **Actions -> Export** and include **BoM Lines -> Structure**.
   For import, use the [example CSV](docs/example-import.csv) and its
   [prerequisites](readme/USAGE.md).

## Adding a third level

Add a self-referential `parent_id` to `mrp.structure.element`, enable `_parent_store`,
and add an indexed `parent_path`. Existing elements remain roots and keep their IDs and
BoM assignments. Reject cycles and extend the component selector and membership
constraint to accept descendants.

## Implemented bonuses

| Item | Feature                                                                                          |
| ---- | ------------------------------------------------------------------------------------------------ |
| P4   | Standard BoM import with element names and membership validation                                 |
| P6   | English labels and Ukrainian translations                                                        |
| P8   | [Model design and guidance for adding a hierarchy](docs/design.md)                               |
| P9   | Automated tests for membership, deletion, access rights, import, export and manufacturing orders |
| P11  | Missing-component banner and **Incomplete Structure** search filter                              |
| P12  | Manufacturing order confirmation identifies the incomplete BoM and its missing-line count        |
| P13  | Deleting a used catalog entry raises a message suggesting archiving                              |

[Acceptance walkthrough](docs/demo.md)
