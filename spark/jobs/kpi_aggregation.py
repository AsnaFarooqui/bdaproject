"""Aggregate raw orders into per-minute KPIs by customer state and product category."""
import os

from pyspark.sql import SparkSession
from pyspark.sql.functions import (
    avg,
    col,
    concat_ws,
    countDistinct,
    date_format,
    explode,
    sum as sum_,
    to_timestamp,
    window,
)

MONGO_URI = os.getenv("MONGO_URI", "mongodb://mongo:27017")
DATABASE = "bda_project"

# Declared up front so the job also succeeds before the first order arrives
ORDER_SCHEMA = """
    order_id STRING,
    timestamp STRING,
    customer_state STRING,
    items ARRAY<STRUCT<product_category: STRING, quantity: INT, price: DOUBLE>>,
    payment_value DOUBLE
"""

spark = (
    SparkSession.builder.appName("Mongo-KPI-Aggregation")
    .config("spark.mongodb.read.connection.uri", MONGO_URI)
    .config("spark.mongodb.write.connection.uri", MONGO_URI)
    .config("spark.sql.shuffle.partitions", "4")
    .getOrCreate()
)

orders = (
    spark.read.format("mongodb")
    .schema(ORDER_SCHEMA)
    .option("database", DATABASE)
    .option("collection", "orders_stream")
    .load()
)

# One row per item, so sales can be attributed to a product category
order_items = orders.withColumn("item", explode("items")).withColumn(
    "event_time", to_timestamp("timestamp")
)

kpis = order_items.groupBy(
    window(col("event_time"), "1 minute"),
    col("customer_state"),
    col("item.product_category"),
).agg(
    countDistinct("order_id").alias("total_orders"),
    sum_(col("item.price") * col("item.quantity")).alias("total_sales"),
    sum_("item.quantity").alias("total_items"),
    avg("payment_value").alias("avg_order_value"),
)

# A stable _id means a re-run replaces existing KPIs instead of duplicating them
result = kpis.select(
    concat_ws(
        "-",
        date_format(col("window.start"), "yyyy-MM-dd-HH-mm"),
        col("customer_state"),
        col("product_category"),
    ).alias("_id"),
    col("window.start").alias("minute"),
    "customer_state",
    "product_category",
    "total_orders",
    "total_sales",
    "total_items",
    "avg_order_value",
)

(
    result.write.format("mongodb")
    .mode("append")
    .option("database", DATABASE)
    .option("collection", "kpi_minute")
    .option("operationType", "replace")
    .save()
)

spark.stop()
