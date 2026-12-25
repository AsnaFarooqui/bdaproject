# Real-Time E-Commerce Analytics Pipeline

A streaming pipeline that simulates online orders, calculates sales KPIs every minute with Apache Spark, and shows them on a live dashboard. Order patterns are learned from the Olist Brazilian e-commerce dataset.

**Tools:** Python, Apache Kafka, MongoDB, Apache Spark, Apache Airflow, Flask, Docker

![KPI dashboard showing sales by minute, category and state](docs/dashboard.png)

## Business problem

Online retail managers who rely on daily batch reports find out about demand changes too late to act on them. This pipeline gives them a view of sales by region and product category that is only a few minutes old.

## How it works

```mermaid
flowchart LR
    G[Order generator] --> K[Kafka]
    K --> C[Consumer]
    C --> M[(MongoDB orders_stream)]
    M --> S[Spark job]
    S --> P[(MongoDB kpi_minute)]
    P --> F[Flask API and dashboard]
    A[Airflow] -. runs every minute .-> S
```

1. The **generator** creates orders whose timing, basket size, categories and customer states follow distributions measured in the Olist data.
2. The **consumer** reads orders from Kafka and stores them in MongoDB.
3. **Airflow** starts a Spark job every minute, which groups orders by minute, state and product category.
4. The **dashboard** reads the KPIs and refreshes every 30 seconds.

## Data model

Each document in `kpi_minute` covers one minute, customer state and product category:

| Field | Meaning |
| --- | --- |
| `minute` | Start of the one-minute window (UTC) |
| `customer_state` | Customer's state |
| `product_category` | Product category, in Portuguese as in the Olist data |
| `total_orders` | Orders that include this category |
| `total_items` | Units sold |
| `total_sales` | Price multiplied by quantity, summed |
| `avg_order_value` | Average full value of those orders |

## Run it

You need Docker with Docker Compose, and about 4 GB of free memory.

```bash
git clone https://github.com/AsnaFarooqui/bdaproject.git
cd bdaproject
docker compose up -d --build
```

The first KPIs appear about two minutes after the containers start.

| Service | Address |
| --- | --- |
| Dashboard | http://localhost:5000 |
| Airflow | http://localhost:8080 (local demo login: `admin` / `admin`) |

To stop everything and delete the stored data, run `docker compose down -v`.

## API

| Endpoint | Returns |
| --- | --- |
| `/kpi/latest` | One KPI document from the most recent minute |
| `/kpi/data` | Recent KPIs, newest first |
| `/kpi/data?category=<name>&state=<code>` | Recent KPIs, filtered by category, state or both |

## Project structure

```
producer/    Order generator, and the script that learns the distributions
consumer/    Kafka to MongoDB consumer
spark/       KPI aggregation job
airflow/     DAG and Airflow image with Spark
dashboard/   Flask API and dashboard page
```

## Retrain the distributions (optional)

The learned values are already saved in `producer/models/stats.json`. To rebuild them, download the [Olist dataset](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) into `data/kaggle/olist/`, then run:

```bash
cd producer
pip install pandas
python train_distributions.py
```

## Possible next step

Orders stay in MongoDB indefinitely. Moving older orders to HDFS as Parquet files would keep the live store small.

Built for a Big Data Analytics course.
