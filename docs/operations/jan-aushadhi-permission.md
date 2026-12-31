# Permission from Jan Aushadhi (PMBI): draft request

**Not sent.** Why it is needed: ADR-081. The addresses are on janaushadhi.gov.in, page "Contact Us" (departments: CEO Office, Information Technology, Marketing & Sales).
Fill in the brackets, and check the wording with the project guide.

> **Subject:** Request for permission to link to janaushadhi.gov.in and to show the product price list and Kendra list
>
> Dear Sir or Madam,
>
> We are final-year engineering students at [college]. We are building ArogyaRakshak, a free, open-source web and phone app that helps patients in India to check hospital and medicine bills.
> It is a student project and earns no money.
>
> When a person checks the price of a medicine, we would like to show them the Jan Aushadhi option. As your copyright and hyperlink policies ask for prior permission, we request it for:
>
> 1. **Links** to the pages "Product & MRP List" and "Locate Kendra". Wording of the links: "Jan Aushadhi price list (official site)" and "Find a Jan Aushadhi Kendra (official site)". They would stand on the page that compares a medicine's price with the NPPA ceiling.
> 2. **The product and MRP list**, shown unchanged, with your name as the source and the date of the list.
> 3. **The Kendra list**, limited to shop code, address, PIN code and district. We would leave out the names of the owners.
>
> If you agree to 2 or 3, please tell us how we should receive updates, and from which date the present list is valid.
> We will remove any of it at once if you ask us to.
>
> Yours faithfully,
> [names], [college and department], [contact], [name of the guide]

## When the answer comes
- Save it outside the repository, and note date, sender and scope here.
- **Yes to links:** allow the two addresses in `apps/web/tests/jan_aushadhi.test.ts` and add them to both `janAushadhi.ts` files.
- **Yes to the lists:** new decision record, a dated file in `packages/dawacheck/dawacheck/data`, and a yearly check like `nppa-yearly-reload.md`.
- **No, or no answer:** nothing changes.
