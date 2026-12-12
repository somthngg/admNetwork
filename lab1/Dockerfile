FROM postgres:15

RUN apt-get update && apt-get install -y --no-install-recommends python3-venv \
    && rm -rf /var/lib/apt/lists/*

ENV PATH="/opt/patroni/bin:$PATH"
RUN python3 -m venv /opt/patroni \
    && pip install --no-cache-dir "patroni[zookeeper]==4.1.5" psycopg2-binary

COPY postgres0.yml postgres1.yml /
USER postgres
