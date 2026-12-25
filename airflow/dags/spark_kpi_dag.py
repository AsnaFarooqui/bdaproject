from datetime import datetime, timedelta

from airflow import DAG
from airflow.operators.bash import BashOperator

with DAG(
    dag_id="spark_kpi_pipeline",
    default_args={
        "owner": "airflow",
        "retries": 1,
        "retry_delay": timedelta(minutes=1),
    },
    start_date=datetime(2025, 1, 1),
    schedule="* * * * *",  # every minute
    catchup=False,
    max_active_runs=1,
) as dag:
    BashOperator(
        task_id="run_spark_kpi_job",
        bash_command=(
            "spark-submit --master 'local[2]' "
            "--jars /opt/spark-jars/mongo-spark-connector.jar "
            "/opt/spark-apps/jobs/kpi_aggregation.py"
        ),
    )
