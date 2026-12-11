# Linters, Git Hooks e Governança de Commits

Especificação dos padrões de qualidade de código, análise estática e automações de hooks locais do repositório **Nagstamon Headless**.

## 1. Git hooks e CI

Os hooks interrompem a execução na primeira falha. O `pre-commit` executa Lint e Validate, o `commit-msg` valida a mensagem com Commitlint e o `pre-push` executa Segurança, Testes e Build.

O GitHub Actions começa com Commitlint em PRs e pushes para `main`. Em seguida, os jobs de Python, Docker, GitHub e Scripts executam os gates aplicáveis em paralelo. Cada job expõe um step por etapa, com nomes como `Lint | Python`.

## 2. Instalação e Execução de Hooks

```bash
# Instalação dos hooks no repositório git local
make app-pre-commit

# Execução manual dos hooks sobre toda a árvore de arquivos
make app-pre-commit-run
make app-pre-push-run
```

## 3. Especificação do Commitlint

A governança de mensagens exige aderência à convenção Conventional Commits (`linters/commitlint.config.mjs`):

- **Tipos Permitidos**: `feat`, `fix`, `docs`, `style`, `refactor`, `perf`, `test`, `build`, `ci`, `chore`, `revert`.
- **Idioma**: Português brasileiro.
- **Estrutura**: `<tipo>(<escopo opcional>): <descrição em letras minúsculas>`.
- **Exemplo**: `feat(alert-engine): adiciona suporte a carência dinâmica por tipo de incidente`.

## 4. Análise de Segurança Estática

- **Gitleaks**: Varredura de credenciais corporativas, tokens de API ou certificados acidentalmente versionados. Configurado em `.gitleaks.toml`.
- **Bandit & Safety**: Auditoria de segurança de código Python e inventário de vulnerabilidades conhecidas em dependências de terceiros.
- **Trivy**: Inspeção de vulnerabilidades conhecidas em camadas de imagem Docker e configurações de infraestrutura.
