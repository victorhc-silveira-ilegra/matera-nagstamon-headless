from __future__ import annotations

import pytest

from domain.services.client_names import client_display_name


@pytest.mark.parametrize(
    ("server_name", "expected"),
    [
        ("alelo", "ALELO"),
        ("99pay", "99PAY"),
        ("cinnecta", "CINNECTA"),
        ("claro", "CLARO"),
        ("condor", "CONDOR"),
        ("coopercard", "COOPERCARD"),
        ("flagship", "FLAGSHIP"),
        ("ibc", "IBC"),
        ("inbursa", "INBURSA"),
        ("natura", "NATURA"),
        ("onekey", "ONEKEY"),
        ("ouribank", "OURIBANK"),
        ("pefisa", "PEFISA"),
        ("revolut", "REVOLUT"),
        ("simpaul", "SIMPAUL"),
        ("travelex", "TRAVELEX"),
        ("alipay", "ALIPAY"),
        ("avenue", "AVENUE"),
        ("bancovr", "BANCO VR"),
        ("bepay-99pay", "BEPAY / 99PAY"),
        ("bitso-nvio", "BITSO / NVIO"),
        ("brinks", "BRINKS"),
        ("contaazul", "CONTA AZUL"),
        ("corascfi", "CORA SCFI"),
        ("cpfl", "CPFL"),
        ("featbank", "FEATBANK"),
        ("finaxis", "FINAXIS"),
        ("focus-souquista", "FOCUS / SOUQUISTA"),
        ("hp", "HP"),
        ("incubadora-flagship", "FLAGSHIP"),
        ("inovanti", "INOVANTI"),
        ("intrabank", "INTRABANK"),
        ("kanastra", "KANASTRA"),
        ("lpgr", "LPGR"),
        ("madeira-uzzipay", "MADEIRA / UZZIPAY"),
        ("matera", "MATERA"),
        ("materasol", "MATERASOL"),
        ("mercadobitcoin", "MERCADO BITCOIN"),
        ("montebravo", "MONTE BRAVO"),
        ("mscred-bms", "MSCRED / BMS"),
        ("neon", "NEON"),
        ("oliveiratrust", "OLIVEIRA TRUST"),
        ("onbank", "ONBANK"),
        ("onidata", "ONIDATA"),
        ("paulista", "PAULISTA"),
        ("principianet", "PRINCIPIANET"),
        ("redasset", "RED ASSET"),
        ("rvt-new-revolut", "REVOLUT"),
        ("stellantis", "STELLANTIS"),
        ("superbid-s4payments", "SUPERBID / S4PAYMENTS"),
        ("torratorra", "TORRA TORRA"),
        ("varcom", "VARCOM"),
        ("vr", "VR"),
        ("vuon", "VUON"),
        ("willbank", "WILL BANK"),
        ("wohpag-bezz", "WOHPAG / BEZZ"),
    ],
)
@pytest.mark.parametrize("prefix", ["", "alertmanager-"])
@pytest.mark.parametrize("suffix", ["", "-prd-mp-s", "-hml-mip"])
def test_client_names_from_nagstamon_inventory(
    server_name: str, expected: str, prefix: str, suffix: str
) -> None:
    assert client_display_name(f"{prefix}{server_name}{suffix}") == expected


@pytest.mark.parametrize(
    ("server_name", "expected"),
    [
        ("  ALERTMANAGER-MERCADOBITCOIN-MEUBANK-MB-PRD-MP-S  ", "MERCADO BITCOIN"),
        ("cliente-novo-prd", "CLIENTE-NOVO-PRD"),
        ("alertmanager-cliente-novo-prd", "ALERTMANAGER-CLIENTE-NOVO-PRD"),
        ("materasol-prd-legados-s", "MATERASOL"),
        ("mercadobitcoinoutro-prd", "MERCADOBITCOINOUTRO-PRD"),
        ("outro-mercadobitcoin-prd", "OUTRO-MERCADOBITCOIN-PRD"),
        ("", "--"),
        ("--", "--"),
    ],
)
def test_unknown_clients_preserve_identity_and_aliases_match_boundaries(
    server_name: str, expected: str
) -> None:
    assert client_display_name(server_name) == expected
