# Integração contínua e publicação no GitHub Actions

Fluxos de automação, ações compostas e gatilhos de execução do repositório **Nagstamon Headless**.

## Esteira principal

O fluxo [ci.yml](workflows/ci.yml) é acionado em PRs e pushes para `main` e manualmente. Commitlint valida as mensagens e libera as verificações de Python, Docker, GitHub e Scripts. Cada etapa chama a verificação correspondente no Makefile. A publicação depende da aprovação das verificações e da atestação de proveniência. Ela ocorre apenas em envios elegíveis para `main`.

O [guia de DevOps](../docs/devops.md) documenta os comandos e os hooks locais.


DAG canônico: [WORKFLOWS.md](workflows/WORKFLOWS.md).
