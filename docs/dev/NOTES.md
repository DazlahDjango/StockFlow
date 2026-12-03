The candidate apps and what each depends on:

Suppliers — nearly standalone. Just supplier identity/contacts/status. Lowest risk, but also lowest value to prove out; it's mostly CRUD and won't stress your architecture.

Procurement — depends on Suppliers + Catalog + Inventory (receiving posts stock movements). High value but it's the most coupling-heavy of the remaining ones, so a weak choice for a first "production-ready" pass.

Sales — depends on Catalog + Inventory (availability, reservation, fulfilment). Medium coupling.

Warehouse — depends only on tenants (and lightly accounts for user-to-warehouse assignment). Sits directly on top of what you've built.
