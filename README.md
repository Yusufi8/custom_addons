# Odoo 18 Custom Addons

Four Odoo 18 modules built for real business needs: car customs tracking, an invoice field with a REST API, an HR self-service portal, and repeat/subscription purchase orders.

## The problem → what I built

Each module started from one business need that standard Odoo did not cover. The short version is below; each module section gives the details.

- A car importer could not sell a car until its customs ID was recorded → customs IDs tied to each serial number, with checks from purchase to delivery.
- Employees had no self-service for leave → a portal with leave requests and manager approval.
- Buyers kept re-keying the same purchase orders → one-click repeat orders and scheduled subscription POs.

## Modules

### car_custom_ids_module_FIXED: Car Custom IDs Workflow (18.0.1.0.0)
**Problem:** each imported car (serial/chassis number) needs a customs ID before it can be sold, and staff were tracking this by hand.
**What I built:**
- "Is Car" flag on products; car products must be Goods with serial tracking.
- "Receive Customs ID" button on received purchase orders creates a customs operation (`CID/yyyy/mm/dd/0001`) pre-filled with the received serials.
- On confirm, each customs ID is written to its serial (`stock.lot`). Customs IDs are unique per company, cannot equal the serial number, and are locked after confirmation. Attachments cannot be deleted after confirmation.
- Sale order lines get a serial picker. Confirming a sale is blocked unless each car line has serials matching the quantity and every serial has a customs ID. A serial cannot be used on two sale orders unless one is cancelled.
- Delivery validation checks that delivered serials match the serials chosen on the sale order.
- Serial list shows a status badge (NEW, READY, PENDING, SOLD) and the linked sale orders.
- Menu: Purchase > Orders > Custom IDs.

### invoice_custom: Invoice Custom (1.1)
**Problem:** the business needed its own confirmation date on invoices and a way for outside systems to create them.
**What I built:**
- A "Confirmed Date" field on invoices, shown and required on posted customer invoices. It is filled in with today's date when a customer invoice is posted (from the form or the API) and is left empty, and it is not copied when an invoice is duplicated. Vendor bills, payments and other journal entries are not affected.
- REST API for customer invoices. POST creates and posts an invoice. PUT, PATCH and DELETE only work on draft invoices.

### portal_hr_eta: Portal HR, Employees & Time Off (18.0.1.1.0)
**Problem:** employees needed self-service for leave without using the Odoo back office.
**What I built:** a portal with leave requests and manager approval.
- Portal home cards for Employees, My Time Off and Approvals (the Approvals card shows for HR managers).
- Employee directory (`/my/employees`): same-company employees, search by name, job title or email, paging, and a detail page.
- My Time Off (`/my/timeoff`): list, detail, and a new-request form with leave type, dates, description and file uploads (saved as the leave's supporting documents). Requests still waiting for approval (To Approve) can be deleted.
- Approvals (`/my/timeoff/approvals`): pending requests of your direct reports (all requests for HR managers), with Approve, Refuse and Delete.
- Approve, Refuse and every Delete button are small forms that send a POST with Odoo's CSRF token. A plain link (for example in an email or on another site) cannot approve, refuse or delete anything.
- Security: portal users get read-only access rights (employee directory, leave types, their own leave). Requests are created and deleted through the portal pages, which check that the leave is yours, your direct report's, or that you are an HR manager.
- REST API for employees (including photo upload and removal), time off and time-off attachments.

### purchase_repeat_order: Purchase Repeat Order (1.0)
**Problem:** buyers kept re-keying the same purchase orders, and some supplies are bought on a fixed schedule.
**What I built:**
- **RO** button: copies a PO as a new draft named `<PO>-RO1`, `-RO2`, and so on. **Close** confirms the PO if needed, marks it done, and hides both buttons. Both buttons appear when the PO is opened from Purchase > Orders > Repeated Orders.
- **Subscription POs** (`SPO/00001`): vendor, product, quantity, price, tax and a frequency (daily to yearly). The flow is Draft → Running → Closed. Raise PO creates an order by hand, and a smart button shows the POs raised.
- A daily scheduled action raises POs for running subscriptions that are due, confirms them when the payment method is Automatic, and emails the vendor from a mail template.

## REST routes

All routes are `type='http'`, `auth='user'` (Odoo login session) and `csrf=False`, and return JSON. Only internal users can call them (portal users get 403). They run as the logged-in user without `sudo()`, so Odoo's access rights decide what each user can read or change, and a failed request saves nothing. PUT line updates only accept lines that belong to that record. `<id>` can be the record id or its name, except where it says `<int>`.

| Module | Route | Methods |
|---|---|---|
| car_custom_ids | `/api/v2/inventory` | GET, POST, OPTIONS |
| car_custom_ids | `/api/v2/inventory/<id>` | GET, PUT, DELETE |
| car_custom_ids | `/api/v2/inventory/<id>/validate` | PATCH |
| car_custom_ids | `/api/v2/purchases`, `/api/v2/sales` | GET, POST, OPTIONS |
| car_custom_ids | `/api/v2/purchases/<id>`, `/api/v2/sales/<id>` | GET, PUT, PATCH, DELETE |
| invoice_custom | `/api/v2/invoices` | GET, POST, OPTIONS |
| invoice_custom | `/api/v2/invoices/<id>` | GET, PUT, PATCH, DELETE |
| portal_hr_eta | `/api/v2/employees` | GET, POST, PATCH, OPTIONS |
| portal_hr_eta | `/api/v2/employees/<int>` | GET, PUT, PATCH, DELETE |
| portal_hr_eta | `/api/v2/employees/<int>/image` | PUT, POST, DELETE |
| portal_hr_eta | `/api/v2/time_off` | GET, POST |
| portal_hr_eta | `/api/v2/time_off/<int>` | GET, HEAD, PUT, PATCH, DELETE |
| portal_hr_eta | `/api/v2/time_off/<int>/attachments` | GET, POST |
| portal_hr_eta | `/api/v2/time_off/<int>/attachments/<int>` | GET, DELETE |

The portal pages in `portal_hr_eta` (`/my/employees`, `/my/timeoff`, `/my/timeoff/new`, `/my/timeoff/approvals`, and their detail, approve, refuse and delete routes) also use `auth='user'`. The logged-in user must be linked to an employee record.

## Tech

Python, Odoo ORM (model inheritance, computed fields, constraints, `create`/`write` overrides), XML form/list/search views and inherited views, QWeb portal templates, HTTP controllers, access rights (`ir.model.access.csv`) and record rules, `ir.sequence`, `ir.cron`, mail templates and chatter.

## Install

Odoo 18.0. The two modules with a short version (`1.0`, `1.1`) in the manifest use Odoo 18 view syntax. `portal_hr_eta` and [hospital_yk](https://github.com/Yusufi8/hospital_yk) can be installed in the same database.

1. Copy the module folders into your Odoo addons path and restart Odoo.
2. Apps > Update Apps List, then install the modules you need.

Dependencies (from each `__manifest__.py`):
- `car_custom_ids_module_FIXED`: stock, purchase, sale, mail.
- `invoice_custom`: account
- `portal_hr_eta`: portal, website, hr, hr_holidays, account, mail
- `purchase_repeat_order`: purchase, stock, sale, hr, account, mail

Built by Yusuf Khan · https://yusufi8.github.io
