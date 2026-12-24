FROM python:3.12-slim@sha256:2c941e860699f878900b0edc2403613c234d4b32eda3cc9fa7036991a2a63c4a AS base
RUN apt-get update && apt-get install -y --no-install-recommends git && apt-get clean
RUN python -m pip install --no-cache-dir --disable-pip-version-check --only-binary=:all: \
    'psycopg[binary]==3.2.13' 'cryptography==46.0.5' 'PyYAML==6.0.3' 'tree-sitter==0.25.2' 'packaging==25.0'
FROM base
COPY src/beadloom /usr/local/lib/python3.12/site-packages/beadloom
COPY ops/github_app /usr/local/lib/python3.12/site-packages/ops/github_app
RUN chmod -R a+rX /usr/local/lib/python3.12/site-packages/ops /usr/local/lib/python3.12/site-packages/beadloom
ENV HOME=/tmp GIT_CONFIG_NOSYSTEM=1 GIT_CONFIG_GLOBAL=/dev/null GIT_TERMINAL_PROMPT=0
WORKDIR /tmp
ENTRYPOINT ["python", "-IBu", "-m", "ops.github_app.service"]
