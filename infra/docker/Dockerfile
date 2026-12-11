FROM python:3.13-slim-trixie@sha256:168d3a5d10f2152f8e8d77b6843ac82c22a846cfefeef7afdf9aa630404e82a7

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
