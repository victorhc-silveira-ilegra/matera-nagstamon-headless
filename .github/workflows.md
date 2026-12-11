# Workflows de Integração Contínua e Release (GitHub Actions)

Especificação técnica dos workflows de automação, composite actions e gatilhos de execução configurados no GitHub Actions para o repositório **Nagstamon Headless**.

## Pipeline principal

O workflow [ci.yml](workflows/ci.yml) é acionado em PRs e pushes para `main` e manualmente. Commitlint valida as mensagens e libera os jobs de Python, Docker, GitHub e Scripts. Cada step chama o gate correspondente no Makefile. A release depende de todos os gates e está disponível em pushes elegíveis para `main`.

O [guia de DevOps](../docs/devops.md) documenta os comandos e os hooks locais.
