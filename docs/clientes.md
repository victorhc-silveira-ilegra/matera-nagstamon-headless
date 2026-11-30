# Identificação de clientes nos alertas

O campo Cliente usa um nome legível em caixa alta. Monitor conserva o nome
técnico completo, e os IDs e chaves de deduplicação permanecem inalterados.

O levantamento das 134 configurações locais do Nagstamon, realizado em
30/11/2026, encontrou 54 nomes de exibição distintos. O catálogo abaixo cobre
os monitores Nagios e Alertmanager cadastrados, incluindo os desabilitados.
Somente identificadores foram usados; URLs e credenciais não fazem parte deste catálogo.
Os nomes compostos preservam as referências presentes no cadastro, sem inferir
razão social ou substituição de marca.

| Prefixo do monitor | Cliente exibido |
| :--- | :--- |
| `99pay` | 99PAY |
| `alelo` | ALELO |
| `alipay` | ALIPAY |
| `avenue` | AVENUE |
| `bancovr` | BANCO VR |
| `bepay-99pay` | BEPAY / 99PAY |
| `bitso-nvio` | BITSO / NVIO |
| `brinks` | BRINKS |
| `cinnecta` | CINNECTA |
| `claro` | CLARO |
| `condor` | CONDOR |
| `contaazul` | CONTA AZUL |
| `coopercard` | COOPERCARD |
| `corascfi` | CORA SCFI |
| `cpfl` | CPFL |
| `featbank` | FEATBANK |
| `finaxis` | FINAXIS |
| `flagship` | FLAGSHIP |
| `focus-souquista` | FOCUS / SOUQUISTA |
| `hp` | HP |
| `ibc` | IBC |
| `inbursa` | INBURSA |
| `incubadora-flagship` | FLAGSHIP |
| `inovanti` | INOVANTI |
| `intrabank` | INTRABANK |
| `kanastra` | KANASTRA |
| `lpgr` | LPGR |
| `madeira-uzzipay` | MADEIRA / UZZIPAY |
| `matera` | MATERA |
| `materasol` | MATERASOL |
| `mercadobitcoin` | MERCADO BITCOIN |
| `montebravo` | MONTE BRAVO |
| `mscred-bms` | MSCRED / BMS |
| `natura` | NATURA |
| `neon` | NEON |
| `oliveiratrust` | OLIVEIRA TRUST |
| `onbank` | ONBANK |
| `onekey` | ONEKEY |
| `onidata` | ONIDATA |
| `ouribank` | OURIBANK |
| `paulista` | PAULISTA |
| `pefisa` | PEFISA |
| `principianet` | PRINCIPIANET |
| `redasset` | RED ASSET |
| `revolut` | REVOLUT |
| `rvt-new-revolut` | REVOLUT |
| `simpaul` | SIMPAUL |
| `stellantis` | STELLANTIS |
| `superbid-s4payments` | SUPERBID / S4PAYMENTS |
| `torratorra` | TORRA TORRA |
| `travelex` | TRAVELEX |
| `varcom` | VARCOM |
| `vr` | VR |
| `vuon` | VUON |
| `willbank` | WILL BANK |
| `wohpag-bezz` | WOHPAG / BEZZ |

O prefixo técnico `alertmanager-` é removido apenas para a busca no catálogo.
A correspondência não diferencia maiúsculas/minúsculas e exige o prefixo completo
ou seguido por hífen; `mercadobitcoinoutro` não corresponde a `mercadobitcoin`.
Os sufixos de ambiente e produto não são exibidos como parte do nome amigável,
mas continuam disponíveis no campo Monitor.

Um cadastro novo sem correspondência aparece com o identificador completo em
caixa alta. Para acrescentar uma identificação, atualize a regra de apresentação
em `app/src/domain/services/client_names.py`, os testes isolados em
`app/tests/unit/domain/test_client_names.py` e este catálogo. A suíte de testes
não lê configurações reais do Nagstamon.
