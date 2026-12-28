# Workflows — DAG real

CI por tecnologia e merge automático somente de patches verificados.
O evento repository_dispatch complementa push na main para merges realizados pelo token do Actions.

```mermaid
flowchart TD
  commitlint["CI - Commitlint"]
  python["CI - Python"]
  docker["CI - Docker"]
  github["CI - GitHub"]
  scripts["CI - Scripts"]
  sast_python["CI - SAST Python"]
  provenance["CI - Proveniência"]
  release["CI - Release"]
  pipeline_summary["CI - Resumo"]
  commitlint --> python
  commitlint --> docker
  commitlint --> github
  commitlint --> scripts
  commitlint --> sast_python
  commitlint --> provenance
  python --> provenance
  docker --> provenance
  github --> provenance
  scripts --> provenance
  sast_python --> provenance
  provenance --> release
  commitlint --> pipeline_summary
  python --> pipeline_summary
  docker --> pipeline_summary
  github --> pipeline_summary
  scripts --> pipeline_summary
  sast_python --> pipeline_summary
  provenance --> pipeline_summary
  release --> pipeline_summary
```

- CI: cancelamento por PR/branch.
- Proveniência: main em push ou integração do Dependabot; consome os artefatos construídos e inventariados pelos gates.
- Release: após proveniência; sincroniza tags, ignora commits técnicos e opt-outs.
- Resumo: todos os jobs, inclusive SAST e proveniência.
- CodeQL: SARIF local obrigatório; publicação mediante CODEQL_UPLOAD_ENABLED=true após confirmar licença.
- Não há CD/Destroy.

Consulte [DevOps](../../docs/devops.md).
