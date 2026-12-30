# A seller gets paid

How does a sale become money for the seller?

1. **commission-engine gets order events** (order-service > commission-engine, `orders.events.v3`) 
2. **ledger gets fees** (commission-engine > ledger, `sellers.fees.v1`) 
3. **ledger-db gets entries** (ledger > ledger-db, `table entries`) 
4. **payouts gets seller balances** (ledger > payouts, `ledger.balances.v1`) 
5. **stripe gets transfers to sellers** (payouts > stripe, `POST /v1/transfers`) 
6. **invoice-maker gets payout to bill** (payouts > invoice-maker, `POST /invoices`) 
7. **file-service gets invoice PDF** (invoice-maker > file-service, `POST /files`) 
8. **media-bucket gets files** (file-service > media-bucket, `signed links`)
