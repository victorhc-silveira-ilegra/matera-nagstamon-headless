from __future__ import annotations

CLIENT_NAMES = {
    "alelo": "ALELO",
    "99pay": "99PAY",
    "cinnecta": "CINNECTA",
    "claro": "CLARO",
    "condor": "CONDOR",
    "coopercard": "COOPERCARD",
    "flagship": "FLAGSHIP",
    "ibc": "IBC",
    "inbursa": "INBURSA",
    "natura": "NATURA",
    "onekey": "ONEKEY",
    "ouribank": "OURIBANK",
    "pefisa": "PEFISA",
    "revolut": "REVOLUT",
    "simpaul": "SIMPAUL",
    "travelex": "TRAVELEX",
    "alipay": "ALIPAY",
    "avenue": "AVENUE",
    "bancovr": "BANCO VR",
    "bepay-99pay": "BEPAY / 99PAY",
    "bitso-nvio": "BITSO / NVIO",
    "brinks": "BRINKS",
    "contaazul": "CONTA AZUL",
    "corascfi": "CORA SCFI",
    "cpfl": "CPFL",
    "featbank": "FEATBANK",
    "finaxis": "FINAXIS",
    "focus-souquista": "FOCUS / SOUQUISTA",
    "hp": "HP",
    "incubadora-flagship": "FLAGSHIP",
    "inovanti": "INOVANTI",
    "intrabank": "INTRABANK",
    "kanastra": "KANASTRA",
    "lpgr": "LPGR",
    "madeira-uzzipay": "MADEIRA / UZZIPAY",
    "matera": "MATERA",
    "materasol": "MATERASOL",
    "mercadobitcoin": "MERCADO BITCOIN",
    "montebravo": "MONTE BRAVO",
    "mscred-bms": "MSCRED / BMS",
    "neon": "NEON",
    "oliveiratrust": "OLIVEIRA TRUST",
    "onbank": "ONBANK",
    "onidata": "ONIDATA",
    "paulista": "PAULISTA",
    "principianet": "PRINCIPIANET",
    "redasset": "RED ASSET",
    "rvt-new-revolut": "REVOLUT",
    "stellantis": "STELLANTIS",
    "superbid-s4payments": "SUPERBID / S4PAYMENTS",
    "torratorra": "TORRA TORRA",
    "varcom": "VARCOM",
    "vr": "VR",
    "vuon": "VUON",
    "willbank": "WILL BANK",
    "wohpag-bezz": "WOHPAG / BEZZ",
}


def client_display_name(server_name: str) -> str:
    """Resolve o nome de apresentação do cliente no alerta."""
    original = server_name.strip()
    normalized = original.casefold().removeprefix("alertmanager-")
    for prefix, label in CLIENT_NAMES.items():
        if normalized == prefix or normalized.startswith(f"{prefix}-"):
            return label
    return original.upper() or "--"
