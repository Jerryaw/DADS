"""
SET50 Stakeholder Social Network
================================
An interactive network mapping the 50 listed companies of the SET50 index to
their major shareholders. Shared institutional and family holders (Thai NVDR,
the Social Security Office, the Ministry of Finance, Charoen Pokphand, Central
Group, PTT, ...) connect the companies into a single social graph.

Run locally:   streamlit run streamlit_app.py
"""

import os
import pandas as pd
import networkx as nx
import streamlit as st
import streamlit.components.v1 as components
from pyvis.network import Network

DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")

SECTOR_COLORS = {
    "Resources":               "#e6550d",
    "Financials":              "#3182bd",
    "Services":                "#31a354",
    "Property & Construction": "#756bb1",
    "Agro & Food":             "#e6b800",
    "Industrials":             "#636363",
    "Technology":              "#d6336c",
}
SHAREHOLDER_COLOR = "#9aa0a6"           # corporate / family holders
HUB_COLOR = "#c0392b"                   # heavily shared holders

st.set_page_config(page_title="SET50 Stakeholder Network",
                   page_icon="🕸️", layout="wide")


@st.cache_data
def load_data():
    companies = pd.read_csv(os.path.join(DATA_DIR, "companies.csv"))
    edges = pd.read_csv(os.path.join(DATA_DIR, "edges.csv"))
    holders = pd.read_csv(os.path.join(DATA_DIR, "shareholders.csv"))
    return companies, edges, holders


def build_graph(companies, edges):
    """Return a networkx graph with typed nodes for metric computation."""
    G = nx.Graph()
    name_by_ticker = dict(zip(companies.ticker, companies.name))
    sector_by_ticker = dict(zip(companies.ticker, companies.sector))
    for t in companies.ticker:
        G.add_node(t, kind="company", label=t,
                   name=name_by_ticker[t], sector=sector_by_ticker[t])
    for _, r in edges.iterrows():
        if r.shareholder not in G:
            G.add_node(r.shareholder, kind="shareholder", label=r.shareholder)
        G.add_edge(r.company, r.shareholder, pct=float(r.pct))
    return G


def make_pyvis(G, holder_degree, physics=True):
    net = Network(height="720px", width="100%", bgcolor="#ffffff",
                  font_color="#222222", notebook=False, directed=False,
                  cdn_resources="remote")
    for node, d in G.nodes(data=True):
        if d["kind"] == "company":
            color = SECTOR_COLORS.get(d["sector"], "#888888")
            size = 18
            title = f"<b>{d['label']}</b><br>{d['name']}<br>Sector: {d['sector']}"
            net.add_node(node, label=d["label"], color=color, size=size,
                         shape="dot", title=title)
        else:
            deg = holder_degree.get(node, 1)
            is_hub = deg >= 3
            color = HUB_COLOR if is_hub else SHAREHOLDER_COLOR
            size = 10 + min(deg, 50) * 1.6
            title = f"<b>{node}</b><br>Holds {deg} SET50 companies"
            net.add_node(node, label=node if deg >= 3 else " ",
                         color=color, size=size, shape="square", title=title)
    for u, v, d in G.edges(data=True):
        net.add_edge(u, v, value=d["pct"],
                     title=f"{d['pct']:.1f}% stake", color="#cccccc")
    net.toggle_physics(physics)
    net.barnes_hut(gravity=-12000, central_gravity=0.25,
                   spring_length=130, spring_strength=0.02)
    return net


# ----------------------------------------------------------------------------
companies, edges, holders = load_data()

st.title("🕸️ SET50 Stakeholder Social Network")
st.caption(
    "Mapping the relationships between the 50 listed companies of the SET50 "
    "index and their major shareholders on the Stock Exchange of Thailand.")

# ---- Sidebar filters -------------------------------------------------------
st.sidebar.header("Filters")
all_sectors = sorted(companies.sector.unique())
sel_sectors = st.sidebar.multiselect("Industry group", all_sectors,
                                      default=all_sectors)

min_pct = st.sidebar.slider("Minimum stake shown (%)", 0.0, 75.0, 0.0, 0.5)

holder_types = sorted(holders.type.unique())
sel_types = st.sidebar.multiselect("Shareholder type", holder_types,
                                   default=holder_types)

only_shared = st.sidebar.checkbox(
    "Only shared shareholders (≥2 companies)", value=False,
    help="Hide single-company holders to reveal the connective backbone.")

focus = st.sidebar.selectbox(
    "Focus on a shareholder (optional)",
    ["— none —"] + list(holders.sort_values("holds_n_companies",
                                             ascending=False).shareholder))

physics = st.sidebar.checkbox("Animate layout (physics)", value=True)
st.sidebar.markdown("---")
st.sidebar.caption(
    "⚠️ Illustrative dataset. Ownership links reflect publicly known patterns; "
    "stake % are approximate. Replace with live SET / SETSMART filings for "
    "production use.")

# ---- Apply filters ---------------------------------------------------------
type_by_holder = dict(zip(holders.shareholder, holders.type))
holder_degree_full = dict(zip(holders.shareholder, holders.holds_n_companies))

f_companies = companies[companies.sector.isin(sel_sectors)]
keep_tickers = set(f_companies.ticker)

f_edges = edges[
    (edges.company.isin(keep_tickers)) &
    (edges.pct >= min_pct) &
    (edges.shareholder.map(type_by_holder).isin(sel_types))
].copy()

if only_shared:
    deg_in_view = f_edges.shareholder.value_counts()
    shared = set(deg_in_view[deg_in_view >= 2].index)
    f_edges = f_edges[f_edges.shareholder.isin(shared)]

if focus != "— none —":
    focus_companies = set(edges[edges.shareholder == focus].company)
    f_edges = f_edges[f_edges.company.isin(focus_companies)]
    keep_tickers &= focus_companies

# drop isolated companies (no surviving edges)
connected = set(f_edges.company) | set(f_edges.shareholder)
f_companies = f_companies[f_companies.ticker.isin(connected)]

# ---- Headline metrics ------------------------------------------------------
c1, c2, c3, c4 = st.columns(4)
c1.metric("Companies shown", f_companies.ticker.nunique())
c2.metric("Shareholders shown", f_edges.shareholder.nunique())
c3.metric("Ownership links", len(f_edges))
top_holder = (f_edges.shareholder.value_counts().idxmax()
              if len(f_edges) else "—")
c4.metric("Most connected holder", top_holder)

tab_net, tab_rank, tab_data = st.tabs(
    ["🌐 Network", "📊 Rankings", "🗂️ Data"])

with tab_net:
    if len(f_edges) == 0:
        st.warning("No relationships match the current filters.")
    else:
        G = build_graph(f_companies, f_edges)
        net = make_pyvis(G, holder_degree_full, physics=physics)
        html = net.generate_html(notebook=False)
        components.html(html, height=740, scrolling=True)
        st.markdown(
            "**Legend** — round nodes = companies (colored by industry group), "
            "square nodes = shareholders (🟥 red = holds ≥3 companies). "
            "Edge thickness ∝ stake %.")
        # sector color key
        legend = "  ".join(
            f"<span style='color:{c};font-weight:700'>●</span> {s}"
            for s, c in SECTOR_COLORS.items())
        st.markdown(legend, unsafe_allow_html=True)

with tab_rank:
    st.subheader("Most connected shareholders")
    rank = (f_edges.groupby("shareholder")
            .agg(companies=("company", "nunique"),
                 avg_stake=("pct", "mean"))
            .reset_index()
            .sort_values("companies", ascending=False))
    rank["type"] = rank.shareholder.map(type_by_holder)
    rank["avg_stake"] = rank["avg_stake"].round(1)
    st.dataframe(rank.head(20), use_container_width=True, hide_index=True)

    st.subheader("Largest single stakes")
    big = f_edges.merge(companies, left_on="company", right_on="ticker")
    big = big[["company", "name", "shareholder", "pct"]].sort_values(
        "pct", ascending=False).head(20)
    st.dataframe(big, use_container_width=True, hide_index=True)

    # network centrality on the full graph
    st.subheader("Companies bridging the most owners")
    Gfull = build_graph(f_companies, f_edges)
    comp_deg = {n: d for n, d in Gfull.degree()
                if Gfull.nodes[n]["kind"] == "company"}
    if comp_deg:
        cd = (pd.DataFrame(comp_deg.items(),
                           columns=["ticker", "n_major_holders"])
              .merge(companies, on="ticker")
              .sort_values("n_major_holders", ascending=False)
              [["ticker", "name", "sector", "n_major_holders"]].head(15))
        st.dataframe(cd, use_container_width=True, hide_index=True)

with tab_data:
    st.subheader("Ownership edges")
    show = f_edges.merge(companies, left_on="company", right_on="ticker")[
        ["company", "name", "sector", "shareholder", "pct"]]
    st.dataframe(show, use_container_width=True, hide_index=True)
    st.download_button("⬇️ Download edges (CSV)",
                       show.to_csv(index=False), "set50_edges.csv", "text/csv")
    st.download_button("⬇️ Download companies (CSV)",
                       companies.to_csv(index=False),
                       "set50_companies.csv", "text/csv")
