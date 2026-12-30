# Where is my parcel?

How does a shopper see where the courier is?

1. **edge-gateway gets scans and positions** (courier-app > edge-gateway, `/partners/courier/*`) 
2. **bff-partners gets partner requests** (edge-gateway > bff-partners, `HTTP with the partner's token`) 
3. **courier-dispatch gets courier scans** (bff-partners > courier-dispatch, `POST /scans`) 
4. **tracking-api gets courier positions** (courier-dispatch > tracking-api, `delivery.positions.v1`) 
5. **When will it arrive?** (tracking-api > eta-predictor, `Eta.Predict`) 
6. **notifier gets "out for delivery"** (tracking-api > notifier, `delivery.status.v1`) 
7. **push-worker gets push messages** (notifier > push-worker, `messages.push`) 
8. **ios-app gets push messages** (push-worker > ios-app, `APNs`)
