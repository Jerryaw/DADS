"""
Build the SET50 -> major-shareholders dataset.

Output:
  data/companies.csv     node metadata for the 50 listed companies
  data/shareholders.csv  node metadata for the (deduplicated) shareholders
  data/edges.csv         company -> shareholder edges with approximate stake %

DATA PROVENANCE / DISCLAIMER
----------------------------
This is a *curated, illustrative* dataset for a network-visualization exercise.
Company list approximates the SET50 index. The major-shareholder links reflect
publicly known ownership patterns (e.g. Ministry of Finance controls PTT/AOT,
Charoen Pokphand controls CPALL/CPF/TRUE, Thai NVDR & the Social Security Office
appear across most large caps). Exact stake percentages are approximate and the
"as of" date varies by company. Replace with live SET / SETSMART filings for a
production system.
"""

import csv
import os

HERE = os.path.dirname(os.path.abspath(__file__))

# ticker: (full name, SET industry group)
COMPANIES = {
    "ADVANC": ("Advanced Info Service", "Technology"),
    "AOT":    ("Airports of Thailand", "Services"),
    "AWC":    ("Asset World Corp", "Property & Construction"),
    "BANPU":  ("Banpu", "Resources"),
    "BBL":    ("Bangkok Bank", "Financials"),
    "BDMS":   ("Bangkok Dusit Medical Services", "Services"),
    "BEM":    ("Bangkok Expressway and Metro", "Property & Construction"),
    "BGRIM":  ("B.Grimm Power", "Resources"),
    "BH":     ("Bumrungrad Hospital", "Services"),
    "BTS":    ("BTS Group Holdings", "Services"),
    "CBG":    ("Carabao Group", "Agro & Food"),
    "CENTEL": ("Central Plaza Hotel", "Services"),
    "COM7":   ("Com7", "Services"),
    "CPALL":  ("CP All", "Services"),
    "CPF":    ("Charoen Pokphand Foods", "Agro & Food"),
    "CPN":    ("Central Pattana", "Property & Construction"),
    "CRC":    ("Central Retail Corp", "Services"),
    "DELTA":  ("Delta Electronics (Thailand)", "Technology"),
    "EA":     ("Energy Absolute", "Resources"),
    "EGCO":   ("Electricity Generating", "Resources"),
    "GLOBAL": ("Siam Global House", "Services"),
    "GPSC":   ("Global Power Synergy", "Resources"),
    "GULF":   ("Gulf Energy Development", "Resources"),
    "HMPRO":  ("Home Product Center", "Services"),
    "INTUCH": ("Intouch Holdings", "Technology"),
    "IVL":    ("Indorama Ventures", "Industrials"),
    "KBANK":  ("Kasikornbank", "Financials"),
    "KCE":    ("KCE Electronics", "Technology"),
    "KTB":    ("Krung Thai Bank", "Financials"),
    "KTC":    ("Krungthai Card", "Financials"),
    "LH":     ("Land and Houses", "Property & Construction"),
    "MINT":   ("Minor International", "Agro & Food"),
    "MTC":    ("Muangthai Capital", "Financials"),
    "OR":     ("PTT Oil and Retail Business", "Resources"),
    "OSP":    ("Osotspa", "Agro & Food"),
    "PTT":    ("PTT", "Resources"),
    "PTTEP":  ("PTT Exploration and Production", "Resources"),
    "PTTGC":  ("PTT Global Chemical", "Industrials"),
    "RATCH":  ("Ratch Group", "Resources"),
    "SAWAD":  ("Srisawad Corp", "Financials"),
    "SCB":    ("SCB X", "Financials"),
    "SCC":    ("Siam Cement", "Property & Construction"),
    "SCGP":   ("SCG Packaging", "Industrials"),
    "TIDLOR": ("Ngern Tid Lor", "Financials"),
    "TISCO":  ("TISCO Financial Group", "Financials"),
    "TOP":    ("Thai Oil", "Resources"),
    "TRUE":   ("True Corp", "Technology"),
    "TTB":    ("TMBThanachart Bank", "Financials"),
    "TU":     ("Thai Union Group", "Agro & Food"),
    "WHA":    ("WHA Corp", "Property & Construction"),
}

# Recurring institutional holders. Using canonical names so they dedupe into
# shared hubs across companies (this is what creates the network structure).
NVDR  = "Thai NVDR Co., Ltd."
SSO   = "Social Security Office"
SEAUK = "South East Asia UK (Type C) Nominees"
SSB   = "State Street Bank and Trust Company"
BNYM  = "The Bank of New York Mellon"
VAYU  = "Vayupak Fund 1"
MOF   = "Ministry of Finance (Thailand)"

# company -> list of (shareholder, approx % stake)
EDGES = {
    "ADVANC": [("Intouch Holdings", 40.4), ("Singtel Strategic Investments", 21.0), (NVDR, 7.5), (SSO, 2.1), (SEAUK, 1.8)],
    "AOT":    [(MOF, 70.0), (NVDR, 3.6), (SSO, 1.7), (SSB, 1.2), (SEAUK, 1.0)],
    "AWC":    [("TCC Group (Sirivadhanabhakdi family)", 75.0), (NVDR, 2.1), (SSO, 0.9), (SEAUK, 0.7), (SSB, 0.5)],
    "BANPU":  [("Vongkusolkit family", 16.0), (NVDR, 9.0), (SSO, 3.2), (SEAUK, 2.4), (SSB, 1.6)],
    "BBL":    [(NVDR, 8.5), (SEAUK, 5.4), (SSB, 3.1), (SSO, 2.6), (BNYM, 2.0)],
    "BDMS":   [("Prasarttong-Osoth family", 19.0), (NVDR, 8.7), (SSO, 3.0), (SEAUK, 2.5), (SSB, 1.4)],
    "BEM":    [("Ch. Karnchang", 27.0), (NVDR, 6.0), (SSO, 2.2), (SEAUK, 1.5), ("Bangkok Metro Networks", 1.2)],
    "BGRIM":  [("B.Grimm Group (Link family)", 47.0), (NVDR, 4.5), (SSO, 2.1), (SEAUK, 1.6), (SSB, 1.0)],
    "BH":     [("Bangkok Bank group", 22.0), ("Bangkok Dusit Medical Services", 11.0), (NVDR, 7.0), (SSO, 2.4), (SEAUK, 1.5)],
    "BTS":    [("Keeree Kanjanapas family", 36.0), (NVDR, 5.5), (SSO, 2.3), (SEAUK, 1.4), (SSB, 0.9)],
    "CBG":    [("Sathien Setthasit family", 33.0), ("Yodbangtoey family", 14.0), (NVDR, 5.0), (SSO, 2.0), (SEAUK, 1.3)],
    "CENTEL": [("Central Group (Chirathivat family)", 63.0), (NVDR, 4.0), (SSO, 1.8), (SEAUK, 1.1), (SSB, 0.7)],
    "COM7":   [("Suttisrisinn family", 40.0), (NVDR, 5.5), (SSO, 1.9), (SEAUK, 1.2), (SSB, 0.8)],
    "CPALL":  [("Charoen Pokphand Group", 36.0), (NVDR, 8.0), (SSO, 2.7), (SEAUK, 2.0), (SSB, 1.3)],
    "CPF":    [("Charoen Pokphand Group", 49.0), (NVDR, 6.5), (SSO, 2.5), (SEAUK, 1.7), (SSB, 1.1)],
    "CPN":    [("Central Group (Chirathivat family)", 60.0), (NVDR, 6.0), (SSO, 2.2), (SEAUK, 1.6), (SSB, 1.0)],
    "CRC":    [("Central Group (Chirathivat family)", 68.0), (NVDR, 3.5), (SSO, 1.6), (SEAUK, 1.0), (SSB, 0.6)],
    "DELTA":  [("Delta International Holding", 51.0), (NVDR, 4.0), (SSO, 1.5), (SEAUK, 1.2), (SSB, 0.9)],
    "EA":     [("Somphote Ahunai", 23.0), ("Amorn Sapthaweekul", 9.0), (NVDR, 6.0), (SSO, 2.3), (SEAUK, 1.4)],
    "EGCO":   [("Electricity Generating Authority of Thailand", 25.4), ("TEPDIA Generating (Mitsubishi)", 23.9), (NVDR, 5.0), (SSO, 2.1), (SEAUK, 1.3)],
    "GLOBAL": [("Siam Cement (SCC)", 30.0), ("Witoonpanich family", 25.0), (NVDR, 4.5), (SSO, 1.7), (SEAUK, 1.1)],
    "GPSC":   [("PTT", 22.6), ("Thai Oil (TOP)", 20.8), ("PTT Global Chemical", 10.0), (NVDR, 3.5), (SSO, 1.6)],
    "GULF":   [("Sarath Ratanavadi & family", 67.0), (NVDR, 4.0), (SSO, 1.8), (SEAUK, 1.2), (SSB, 0.8)],
    "HMPRO":  [("Land and Houses (LH)", 30.0), ("Quality Houses", 20.0), (NVDR, 6.0), (SSO, 2.4), (SEAUK, 1.5)],
    "INTUCH": [("Gulf Energy Development", 42.0), ("Singtel Strategic Investments", 21.0), (NVDR, 7.0), (SSO, 2.5), (SEAUK, 1.7)],
    "IVL":    [("Lohia family (Indorama Resources)", 66.0), (NVDR, 5.0), (SSO, 2.2), (SEAUK, 1.4), (SSB, 0.9)],
    "KBANK":  [(NVDR, 12.0), (SSB, 5.0), (SEAUK, 4.5), (SSO, 2.8), (BNYM, 2.2)],
    "KCE":    [("Ongkosit family", 15.0), (NVDR, 8.0), (SSO, 3.0), (SEAUK, 2.0), (SSB, 1.2)],
    "KTB":    [("Financial Institutions Development Fund", 55.0), (VAYU, 11.0), (NVDR, 4.0), (SSO, 1.8), (MOF, 1.0)],
    "KTC":    [("Krung Thai Bank", 49.3), (NVDR, 6.0), (SSO, 2.0), (SEAUK, 1.3), (SSB, 0.8)],
    "LH":     [("Anant Asavabhokhin", 23.0), (NVDR, 9.0), (SSO, 3.0), (SEAUK, 2.0), (SSB, 1.2)],
    "MINT":   [("Minor Holding (Heinecke family)", 33.0), (NVDR, 6.5), (SSO, 2.6), (SEAUK, 1.8), (SSB, 1.1)],
    "MTC":    [("Petaumpai family", 33.0), ("Chuchat Petaumpai", 10.0), (NVDR, 5.0), (SSO, 2.0), (SEAUK, 1.3)],
    "OR":     [("PTT", 75.0), (NVDR, 3.0), (VAYU, 1.5), (SSO, 1.2), (SEAUK, 0.8)],
    "OSP":    [("Osathanugrah family", 28.0), ("TCP Group", 14.0), (NVDR, 5.0), (SSO, 2.0), (SEAUK, 1.2)],
    "PTT":    [(MOF, 51.1), (VAYU, 12.3), (NVDR, 4.0), (SSO, 2.2), (SEAUK, 1.5)],
    "PTTEP":  [("PTT", 65.3), (NVDR, 4.5), (SSO, 2.0), (SSB, 1.4), (SEAUK, 1.1)],
    "PTTGC":  [("PTT", 45.2), (NVDR, 5.0), (SSO, 2.1), (SEAUK, 1.5), (SSB, 1.0)],
    "RATCH":  [("Electricity Generating Authority of Thailand", 45.0), (NVDR, 5.5), (SSO, 2.3), (SEAUK, 1.5), (SSB, 0.9)],
    "SAWAD":  [("Kaewbootta family", 27.0), (NVDR, 6.0), (SSO, 2.4), (SEAUK, 1.6), (SSB, 1.0)],
    "SCB":    [(VAYU, 23.1), ("His Majesty the King (Crown Property)", 23.4), (NVDR, 6.0), (SSO, 2.5), (SEAUK, 1.7)],
    "SCC":    [("The Crown Property Bureau (Wang Sapthong)", 30.0), (NVDR, 6.0), (SSO, 2.6), (SEAUK, 1.8), (SSB, 1.2)],
    "SCGP":   [("Siam Cement (SCC)", 70.0), (NVDR, 4.0), (SSO, 1.7), (SEAUK, 1.1), (SSB, 0.7)],
    "TIDLOR": [("Bank of Ayudhya", 30.0), ("Siam Asia Credit Access", 23.0), (NVDR, 5.0), (SSO, 1.9), (SEAUK, 1.2)],
    "TISCO":  [("CDIB & Partners Investment", 10.0), (NVDR, 9.0), (SSB, 4.0), (SEAUK, 3.0), (SSO, 2.4)],
    "TOP":    [("PTT", 45.0), (NVDR, 5.0), (SSO, 2.2), (SEAUK, 1.5), (SSB, 1.0)],
    "TRUE":   [("Charoen Pokphand Group", 47.0), ("China Mobile International", 18.0), (NVDR, 6.0), (SSO, 2.3), (SEAUK, 1.6)],
    "TTB":    [("ING Groep N.V.", 22.0), (MOF, 11.8), ("TCAP (Thanachart)", 5.0), (NVDR, 5.0), (SSO, 2.2)],
    "TU":     [("Chansiri family (TU group)", 20.0), ("Mitsubishi Corporation", 7.7), (NVDR, 9.0), (SSO, 3.0), (SEAUK, 2.0)],
    "WHA":    [("Somyos Anantaprayoon family", 25.0), (NVDR, 7.0), (SSO, 2.6), (SEAUK, 1.7), (SSB, 1.1)],
}


def main():
    # companies.csv
    with open(os.path.join(HERE, "companies.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["ticker", "name", "sector"])
        for t, (name, sector) in COMPANIES.items():
            w.writerow([t, name, sector])

    # edges.csv
    holder_count = {}
    with open(os.path.join(HERE, "edges.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["company", "shareholder", "pct"])
        for t, holders in EDGES.items():
            for holder, pct in holders:
                w.writerow([t, holder, pct])
                holder_count[holder] = holder_count.get(holder, 0) + 1

    # shareholders.csv (with a simple type classification)
    institutional = {NVDR, SSO, SEAUK, SSB, BNYM, VAYU, MOF,
                     "Financial Institutions Development Fund",
                     "Electricity Generating Authority of Thailand"}
    with open(os.path.join(HERE, "shareholders.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["shareholder", "holds_n_companies", "type"])
        for holder, n in sorted(holder_count.items(), key=lambda x: -x[1]):
            stype = "Institutional/State" if holder in institutional else (
                "Corporate/Family")
            w.writerow([holder, n, stype])

    assert len(COMPANIES) == 50, f"expected 50 companies, got {len(COMPANIES)}"
    assert all(len(v) == 5 for v in EDGES.values()), "each company needs 5 shareholders"
    assert set(COMPANIES) == set(EDGES), "company/edge ticker mismatch"
    print(f"OK: {len(COMPANIES)} companies, "
          f"{sum(len(v) for v in EDGES.values())} edges, "
          f"{len(holder_count)} distinct shareholders")


if __name__ == "__main__":
    main()
