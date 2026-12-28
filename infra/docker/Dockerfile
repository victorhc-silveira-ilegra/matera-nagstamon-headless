FROM python:3.13-slim-trixie@sha256:8ecf205d1da0963036b80808e1d91b2a92c6eb305ecf9e663b5b4934e33d0f1f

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
