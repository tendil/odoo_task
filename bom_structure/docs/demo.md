# Acceptance walkthrough

Use a clean demo database and an English profile. Allow 10-15 minutes.

1. Open **Manufacturing -> Configuration -> BoM Structure**. Show the two groups and
   five elements. Open Consumables and show both groups.
2. Create a manufacturing BoM. The header fields are visible and the Structure column is
   hidden. Switch to Kit, check that the fields disappear, then switch back.
3. Enable Structure and try to save without a group. The form requires a group. Clear
   the checkbox and select Office Chair. Structure turns on.
4. Add five components. The selector offers the four chair elements. Wooden Parts
   belongs to Writing Desk only. Fill four lines and save. The fifth stays red and
   appears in the warning. Fill it and save again.
5. Select Writing Desk. Check that all assignments clear and a notification appears.
   Click Discard and verify the saved values. Repeat with the checkbox cleared and check
   that the column disappears.
6. Try deleting a used element, archive it, then reopen the BoM. Its name is still
   present. Add a new line and verify the archived element is absent from the selection.
   Create and delete an unused element.
7. Select the BoM in the list and use **Actions -> Export**. Export the BoM name and
   quantity, component, component quantity, unit and structure. Compare the resulting
   rows with the saved component lines.
8. Leave a component unassigned and save. Find the BoM with **Incomplete Structure**.
   Confirm a draft manufacturing order using this BoM. Check the BoM name and missing
   count in the error. Fill the line and confirm again.
9. Show the installation and upgrade test summaries from the clean database.
