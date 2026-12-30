# invoice-maker

Makes the PDF of an invoice.

- Where: Harbor platform / Payments
- Repo: invoice-maker
- Proof: invoice-maker/deploy/service.yaml:12@0123abc

## Gets

- `POST /invoices` (http) from [payouts](payouts.md), live. 
  - Proof: `payouts/src/invoice-maker.txt:34@0123abc`

## Sends

- `POST /files` (http) to [file-service](file-service.md), live. 
  - Proof: `invoice-maker/src/file-service.txt:17@0123abc`
