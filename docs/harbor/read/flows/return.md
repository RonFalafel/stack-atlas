# A return

How does a returned parcel become a refund?

1. **returns-service gets return request** (bff-shop > returns-service, `POST /returns`) 
2. **label-printer gets return label** (returns-service > label-printer, `POST /labels`) 
3. **stock-service gets returns received** (returns-service > stock-service, `returns.received.v1`) 
4. **refunds gets returns received** (returns-service > refunds, `returns.received.v1`) 
5. **payment-gateway gets refund** (refunds > payment-gateway, `POST /payments/{id}/refund`) 
6. **ledger gets refunds** (refunds > ledger, `payments.refunds.v1`) 
7. **notifier gets refunds** (refunds > notifier, `payments.refunds.v1`) 
8. **email-worker gets emails** (notifier > email-worker, `messages.email`) 
9. **sendgrid gets emails** (email-worker > sendgrid, `POST /v3/mail/send`)
