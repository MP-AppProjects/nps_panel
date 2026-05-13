import streamlit as st
import plotly.graph_objects as go
import pandas as pd
import numpy as np


def compute_nps(df):
    if df.empty:
        return 0
    p = (df["ocena_nps"] >= 9).sum()
    d = (df["ocena_nps"] <= 6).sum()
    return round((p - d) / len(df) * 100, 1) if len(df) else 0


def render_bank_selector(df_drivers, key_prefix="map"):
    banks = sorted(df_drivers["bank"].unique())
    selected = st.selectbox(
        "Wybierz bank do analizy driverow",
        banks,
        index=banks.index("mBank") if "mBank" in banks else 0,
        key=f"{key_prefix}_bank_sel",
    )
    return selected


def render_impact_map(df_filtered, df_drivers):
    st.markdown("### Mapa wplyw x incydencja")

    # Bank selector
    col_sel, col_info = st.columns([2, 3])
    with col_sel:
        bank = render_bank_selector(df_drivers, key_prefix="map")
    with col_info:
        df_bank_resp = df_filtered[df_filtered["bank"] == bank]
        nps_val = compute_nps(df_bank_resp)
        n = len(df_bank_resp)
        st.metric(f"rNPS {bank}", f"{nps_val:.1f}", help=f"N={n} respondentow w wybranym filtrze")

    df_d = df_drivers[df_drivers["bank"] == bank].copy()

    st.caption(
        f"Kazda kropka = jeden epizod ({bank}). "
        "Os X = jak czesto klienci maja z nim kontakt (incydencja). "
        "Os Y = jak mocno wplywa na rNPS. Rozmiar = potencjal poprawy."
    )

    # Enrich with live scores from filtered respondents
    ep_scores = (
        df_bank_resp.groupby("epizod")["ocena_epizodu"].mean()
        .reset_index().rename(columns={"ocena_epizodu": "avg_score_live"})
    )
    df_d = df_d.merge(ep_scores, on="epizod", how="left")
    df_d["avg_score_live"] = df_d["avg_score_live"].fillna(df_d["srednia_ocena"])

    med_x = df_d["incydencja"].median()
    med_y = df_d["wplyw_laczny"].median()

    def quadrant(row):
        if row["incydencja"] >= med_x and row["wplyw_laczny"] >= med_y:
            return "Szybkie wygrane"
        elif row["incydencja"] < med_x and row["wplyw_laczny"] >= med_y:
            return "Strategiczne"
        elif row["incydencja"] >= med_x and row["wplyw_laczny"] < med_y:
            return "Monitoring"
        else:
            return "Niski priorytet"

    df_d["cwwiartka"] = df_d.apply(quadrant, axis=1)

    color_map = {
        "Szybkie wygrane": "#e74c3c",
        "Strategiczne": "#e67e22",
        "Monitoring": "#f1c40f",
        "Niski priorytet": "#27ae60",
    }
    label_map = {
        "Szybkie wygrane": "Szybkie wygrane",
        "Strategiczne": "Strategiczne",
        "Monitoring": "Monitoring",
        "Niski priorytet": "Niski priorytet",
    }

    fig = go.Figure()

    shapes = [
        dict(type="rect", x0=med_x, x1=1.05, y0=med_y, y1=0.80, fillcolor="rgba(231,76,60,0.06)", line_width=0),
        dict(type="rect", x0=-0.05, x1=med_x, y0=med_y, y1=0.80, fillcolor="rgba(230,126,34,0.06)", line_width=0),
        dict(type="rect", x0=med_x, x1=1.05, y0=-0.05, y1=med_y, fillcolor="rgba(241,196,15,0.06)", line_width=0),
        dict(type="rect", x0=-0.05, x1=med_x, y0=-0.05, y1=med_y, fillcolor="rgba(39,174,96,0.06)", line_width=0),
    ]

    y_max = df_d["wplyw_laczny"].max() * 1.1
    annotations = [
        dict(x=(med_x+1.0)/2, y=y_max*0.97, text="<b>SZYBKIE WYGRANE</b>", showarrow=False, font=dict(size=10, color="#e74c3c"), opacity=0.6),
        dict(x=med_x/2,        y=y_max*0.97, text="<b>STRATEGICZNE</b>",    showarrow=False, font=dict(size=10, color="#e67e22"), opacity=0.6),
        dict(x=(med_x+1.0)/2, y=0.01,       text="<b>MONITORING</b>",       showarrow=False, font=dict(size=10, color="#c9a800"), opacity=0.6),
        dict(x=med_x/2,        y=0.01,       text="<b>NISKI PRIORYTET</b>",  showarrow=False, font=dict(size=10, color="#27ae60"), opacity=0.6),
    ]

    for quad, color in color_map.items():
        df_q = df_d[df_d["cwwiartka"] == quad]
        fig.add_trace(go.Scatter(
            x=df_q["incydencja"],
            y=df_q["wplyw_laczny"],
            mode="markers+text",
            name=label_map[quad],
            text=df_q["epizod"].apply(lambda x: x[:24] + "..." if len(x) > 24 else x),
            textposition="top center",
            textfont=dict(size=9),
            marker=dict(
                size=df_q["potencjal_poprawy"] * 100 + 12,
                color=color, opacity=0.82,
                line=dict(width=1.5, color="white"),
            ),
            customdata=df_q[["epizod", "avg_score_live", "potencjal_poprawy", "rank"]].values,
            hovertemplate=(
                "<b>%{customdata[0]}</b><br>"
                "Wplyw laczny: %{y:.3f}<br>"
                "Incydencja: %{x:.0%}<br>"
                "Sr. ocena: %{customdata[1]:.1f}/10<br>"
                "Potencjal poprawy: %{customdata[2]:.3f}<br>"
                "Rank: #%{customdata[3]}<extra></extra>"
            ),
        ))

    fig.add_vline(x=med_x, line_dash="dash", line_color="gray", opacity=0.4)
    fig.add_hline(y=med_y, line_dash="dash", line_color="gray", opacity=0.4)

    fig.update_layout(
        shapes=shapes, annotations=annotations,
        xaxis=dict(title="Incydencja (czestotliwosc epizodu)", tickformat=".0%", range=[-0.02, 1.02]),
        yaxis=dict(title="Sila wplywu na rNPS (impact)", range=[-0.02, y_max]),
        height=560,
        legend=dict(orientation="h", yanchor="bottom", y=-0.22, xanchor="center", x=0.5),
        margin=dict(l=60, r=20, t=20, b=60),
        plot_bgcolor="white", paper_bgcolor="white",
    )
    fig.update_xaxes(showgrid=True, gridcolor="#f0f0f0")
    fig.update_yaxes(showgrid=True, gridcolor="#f0f0f0")

    st.plotly_chart(fig, use_container_width=True)

    # Comparison toggle
    with st.expander("Porownaj z innym bankiem"):
        other_banks = [b for b in sorted(df_drivers["bank"].unique()) if b != bank]
        bank2 = st.selectbox("Drugi bank", other_banks, key="map_bank2")
        df_d2 = df_drivers[df_drivers["bank"] == bank2].copy()

        compare_df = df_d[["epizod", "wplyw_laczny", "incydencja", "srednia_ocena"]].copy()
        compare_df.columns = ["Epizod", f"Impact {bank}", f"Incydencja {bank}", f"Ocena {bank}"]
        df_d2_slim = df_d2[["epizod", "wplyw_laczny", "incydencja", "srednia_ocena"]].copy()
        df_d2_slim.columns = ["Epizod", f"Impact {bank2}", f"Incydencja {bank2}", f"Ocena {bank2}"]
        merged = compare_df.merge(df_d2_slim, on="Epizod")
        merged[f"Delta oceny ({bank} vs {bank2})"] = (merged[f"Ocena {bank}"] - merged[f"Ocena {bank2}"]).round(1)
        st.dataframe(
            merged.sort_values(f"Impact {bank}", ascending=False).style
            .background_gradient(subset=[f"Ocena {bank}", f"Ocena {bank2}"], cmap="RdYlGn"),
            use_container_width=True, hide_index=True
        )

    st.markdown("#### Tabela epizodow wg cwwiartki")
    disp = df_d[["rank", "epizod", "cwwiartka", "wplyw_laczny", "incydencja", "avg_score_live", "potencjal_poprawy"]].copy()
    disp.columns = ["#", "Epizod", "Cwwiartka", "Wplyw laczny", "Incydencja", "Sr. ocena", "Potencjal"]
    st.dataframe(
        disp.sort_values("Wplyw laczny", ascending=False).style
        .background_gradient(subset=["Wplyw laczny", "Potencjal"], cmap="RdYlGn"),
        use_container_width=True, hide_index=True,
    )
