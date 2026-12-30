# Clicks teach the ranking

How do yesterday's clicks change today's results?

1. **edge-gateway gets shop requests** (web-shop > edge-gateway, `GET /shop/* , POST /shop/*`) 
2. **event-collector gets clicks and views** (edge-gateway > event-collector, `POST /events`) 
3. **stream-enricher gets clicks and views** (event-collector > stream-enricher, `events.raw.v2`) 
4. **lake-loader gets clean events** (stream-enricher > lake-loader, `events.clean.v2`) 
5. **data-warehouse gets everything** (lake-loader > data-warehouse, `COPY INTO raw.*`) 
6. **model-registry gets trained models** (model-trainer > model-registry, `PUT /models/{name}`) 
7. **model-registry gets ranking model** (search-ranker > model-registry, `GET /models/ranker`)
