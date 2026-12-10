# Models and validation

| Model                                               | Responsibility                                                                                                                                              |
| --------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `mrp.structure.product` and `mrp.structure.element` | Share one Many2many table. Editing either side checks for component assignments that the change would invalidate.                                           |
| `mrp.bom`                                           | Stores the checkbox and product group. Onchange clears the form buffer. A saved group change clears old assignments before applying incoming line commands. |
| `mrp.bom.line`                                      | Stores an optional element. The selection domain filters the UI. A constraint checks membership for writes, imports and RPC.                                |
| `mrp.production`                                    | Before confirmation, one grouped query counts missing assignments for the selected structured BoMs. An error identifies an incomplete BoM and its count.    |

Both references to the catalog use `ondelete="restrict"`. Deletion checks include
archived BoMs and documents in other companies. They disclose only whether a reference
exists. Existing assignments remain readable after archiving.

To add a third level, introduce a self-referential `parent_id` on elements, an indexed
`parent_path` and `_parent_store = True`. Existing elements become roots and retain
their IDs. Reject cycles and extend both the selection domain and the membership
constraint to accept descendants.

## Concurrent catalog edits

If one transaction assigns an element to a BoM line while another removes that element
from the same group, both membership checks can pass before either transaction commits.
The line can then reference an element outside its group. Strict enforcement requires a
database-level integrity guarantee for the group-element pair or coordinated writes to a
shared record.
