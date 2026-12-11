FROM python:3.13-slim-trixie@sha256:168d3a5d10f2152f8e8d77b6843ac82c22a846cfefeef7afdf9aa630404e82a7

ENV PYTHONUNBUFFERED=1
WORKDIR /app

RUN apt-get update \
    && apt-get -y upgrade \
    && rm -rf /var/lib/apt/lists/*

COPY app /opt/nagstamon-headless
RUN python -m pip install --no-cache-dir --upgrade pip==26.3.1 \
    && python -m pip install --no-cache-dir -r /opt/nagstamon-headless/requirements.txt \
    && python -m pip install --no-cache-dir /opt/nagstamon-headless \
    && python -m pip uninstall --yes setuptools pip \
    && rm -rf /usr/local/lib/python3.13/ensurepip /opt/nagstamon-headless

CMD ["nagstamon-headless"]
