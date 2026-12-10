1. Open a BoM of type **Manufacture this Product** and select a **Product
   Group**. The **Structure** checkbox turns on and the component column appears.
2. Select an element for each component. You can save an incomplete BoM and
   find it with the **Incomplete Structure** filter. Fill in all component
   structures before confirming a manufacturing order that uses this BoM.
3. Changing the group, clearing the checkbox or switching to a kit clears the
   assignments. Click **Discard** before saving to restore the saved values.
4. Archive a used element to hide it from new selections and retain its name on
   existing component lines.

**Export.** In the BoM list, use **Actions -> Export**. Select Display Name
and Quantity, then expand BoM Lines and select Component, Quantity, Unit of
Measure and Structure.

**Import.** For the example CSV, load the demo catalog, use an English profile
and create three products named Training Chair, Training Frame and Training
Bolt. Import the CSV from the BoM list. Replace Metal Parts with Wooden Parts
to check rejection of an element outside the group. Use external IDs when
names are ambiguous or when updating existing component lines.
