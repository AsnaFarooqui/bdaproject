FROM apache/airflow:2.9.1

# Spark runs in local mode inside this container, so it needs Java
COPY --from=eclipse-temurin:17-jre /opt/java/openjdk /opt/java/openjdk
ENV JAVA_HOME=/opt/java/openjdk

RUN pip install --no-cache-dir pyspark==3.5.1
ADD --chown=airflow:root https://repo1.maven.org/maven2/org/mongodb/spark/mongo-spark-connector_2.12/10.3.0/mongo-spark-connector_2.12-10.3.0-all.jar /opt/spark-jars/mongo-spark-connector.jar
