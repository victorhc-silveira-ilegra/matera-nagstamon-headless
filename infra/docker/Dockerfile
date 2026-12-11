FROM python:3.11-slim-trixie@sha256:7032841967d07aa3353905945dc186901c89b6b319c61425f4439f677a4a8a34

ENV PYTHONUNBUFFERED=1
WORKDIR /app

RUN apt-get update \
    && apt-get -y upgrade \
    && rm -rf /var/lib/apt/lists/*

COPY app /opt/nagstamon-headless
RUN pip install --no-cache-dir -r /opt/nagstamon-headless/requirements.txt \
    && pip install --no-cache-dir /opt/nagstamon-headless \
    && pip uninstall --yes setuptools \
    && rm -rf /opt/nagstamon-headless

CMD ["nagstamon-headless"]
