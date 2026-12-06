-- Индексы под типовые запросы

CREATE INDEX idx_reviews_product_id   ON reviews(product_id);
CREATE INDEX idx_reviews_created_at   ON reviews(created_at DESC);
CREATE INDEX idx_reviews_unprocessed  ON reviews(processed) WHERE processed = FALSE;
CREATE INDEX idx_analysis_sentiment   ON analysis_results(sentiment);