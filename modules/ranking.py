import streamlit as st
import plotly.graph_objects as go
import pandas as pd
import numpy as np

BANK_COLORS = {
    "mBank": "#e74c3c", "ING": "#e67e22", "PKO BP": "#2980b9",
    "Pekao SA": "#8e44ad", "Santander": "#c0392b",
    "Millennium": "#16a085", "Alior": "#d35400", "Revolut": "#2c3e50",
}


def nps_by_group(df, group_col):
    results = []
    for grp, sub in df.groupby(group_col):
        p = (sub["ocena_nps"] >= 9).sum()
        d = (sub["ocena_nps"] <= 6).sum()
        n = len(sub)
        results.append({
            "Segment": grp,
            "NPS": round((p - d) / n * 100, 1) if n else 0,
            "N": n,
            "Promotorzy %": round(p / n * 100, 1) if n else 0,
            "Krytycy %": round(d / n * 100, 1) if n else 0,
        })
    return pd.DataFrame(results).sort_values("NPS", ascending=False)


def seg_bar(df_seg, color_col="NPS", title_x="Segment"):
    fig = go.Figure(go.Bar(
        x=df_seg["Segment"], y=df_seg[color_col],
        marker_color=df_seg[color_col].apply(
            lambda v: "#27ae60" if v > 30 else "#e67e22" if v > 10 else "#e74c3c"
        ),
        text=df_seg[color_col].apply(lambda v: f"{v:.0f}"),
        textposition="outside",
    ))
    fig.update_layout(
        height=300, margin=dict(l=20, r=20, t=20, b=20),
        plot_bgcolor="white", paper_bgcolor="white",
        yaxis=dict(title="rNPS", gridcolor="#f0f0f0"),
        xaxis=dict(title=title_x),
    )
    return fig


def render_ranking(df_respondents, df_ranking, filters):
    st.markdown("### Ranking NPS & trendy")

    banks = filters["banks"]
    latest_month = sorted(df_ranking["miesiac"].unique())[-1]

    # --- Latest ranking ---
    st.markdown("#### Aktualny ranking rNPS")
    df_latest = df_ranking[(df_ranking["miesiac"] == latest_month) & df_ranking["bank"].isin(banks)]
    df_latest = df_latest.sort_values("nps", ascending=False).reset_index(drop=True)
    df_latest["rank"] = df_latest.index + 1
    df_latest["medal"] = df_latest["rank"].map({1: "1", 2: "2", 3: "3"}).fillna(df_latest["rank"].astype(str))

    cols = st.columns(min(len(df_latest), 4))
    for i, (_, row) in enumerate(df_latest.iterrows()):
        if i >= len(cols):
            break
        cols[i].metric(
            f"#{row['rank']} {row['bank']}",
            f"NPS: {row['nps']}",
            help=f"N={row['n_respondentow']} | {latest_month}"
        )
    st.caption(f"Dane za {latest_month}")

    # --- Trend chart ---
    st.markdown("#### Trend rNPS w czasie")
    df_trend = df_ranking[df_ranking["bank"].isin(banks)].sort_values("miesiac")

    fig = go.Figure()
    for bank in banks:
        df_b = df_trend[df_trend["bank"] == bank]
        color = BANK_COLORS.get(bank, "#7f8c8d")
        lw = 3 if bank == "mBank" else 1.5
        dash = "solid" if bank == "mBank" else "dot"
        fig.add_trace(go.Scatter(
            x=df_b["miesiac"], y=df_b["nps"], name=bank,
            mode="lines+markers",
            line=dict(color=color, width=lw, dash=dash),
            marker=dict(size=6 if bank == "mBank" else 4),
            hovertemplate=f"<b>{bank}</b><br>Miesiac: %{{x}}<br>NPS: %{{y}}<extra></extra>",
        ))
    fig.add_hline(y=0, line_color="gray", line_dash="dash", opacity=0.3)
    fig.update_layout(
        height=420, margin=dict(l=20, r=20, t=20, b=20),
        plot_bgcolor="white", paper_bgcolor="white",
        legend=dict(orientation="h", yanchor="bottom", y=-0.22, xanchor="center", x=0.5),
        xaxis=dict(title="Miesiac", gridcolor="#f0f0f0"),
        yaxis=dict(title="rNPS", gridcolor="#f0f0f0"),
    )
    st.plotly_chart(fig, use_container_width=True)

    # --- Segmentation per selected bank ---
    st.markdown("#### Rozklad NPS wg segmentow")
    seg_bank = st.selectbox(
        "Wybierz bank do segmentacji",
        sorted(df_respondents["bank"].unique()),
        index=list(sorted(df_respondents["bank"].unique())).index("mBank")
            if "mBank" in df_respondents["bank"].unique() else 0,
        key="rank_seg_bank"
    )
    df_seg_src = df_respondents[df_respondents["bank"] == seg_bank]

    seg_cols = {
        "Wiek": "wiek",
        "Kanal": "kanal",
        "Relacja": "relacja",
        "Dochod": "dochod",
        "Miasto": "miasto",
        "Wyksztalcenie": "wyksztalcenie",
        "Stan zawodowy": "stan_zawodowy",
    }

    tab_objects = st.tabs(list(seg_cols.keys()))
    for tab, (label, col) in zip(tab_objects, seg_cols.items()):
        with tab:
            if col not in df_seg_src.columns:
                st.info(f"Kolumna '{col}' niedostepna.")
                continue
            df_seg = nps_by_group(df_seg_src, col)
            st.plotly_chart(seg_bar(df_seg, title_x=label), use_container_width=True)
            st.dataframe(df_seg, use_container_width=True, hide_index=True)

    # --- Promotor/Pasywny/Krytyk ---
    st.markdown("#### Sklad NPS - Promotorzy / Pasywni / Krytycy")
    df_comp = df_ranking[(df_ranking["bank"].isin(banks)) & (df_ranking["miesiac"] == latest_month)]
    df_comp = df_comp.sort_values("nps", ascending=False)

    fig3 = go.Figure()
    fig3.add_trace(go.Bar(name="Promotorzy", x=df_comp["bank"],
                          y=df_comp["promotorzy_pct"] * 100, marker_color="#27ae60"))
    fig3.add_trace(go.Bar(name="Pasywni", x=df_comp["bank"],
                          y=df_comp["pasywni_pct"] * 100, marker_color="#f1c40f"))
    fig3.add_trace(go.Bar(name="Krytycy", x=df_comp["bank"],
                          y=df_comp["krytycy_pct"] * 100, marker_color="#e74c3c"))
    fig3.update_layout(
        barmode="group", height=360, margin=dict(l=20, r=20, t=20, b=20),
        plot_bgcolor="white", paper_bgcolor="white",
        yaxis=dict(title="% respondentow", gridcolor="#f0f0f0"),
        legend=dict(orientation="h", y=-0.2, x=0.5, xanchor="center"),
    )
    st.plotly_chart(fig3, use_container_width=True)

    # --- Episode scores heatmap across banks ---
    st.markdown("#### Heatmapa ocen epizodow — wszystkie banki")
    ep_pivot = df_respondents.groupby(["bank", "epizod"])["ocena_epizodu"].mean().reset_index()
    ep_pivot = ep_pivot.pivot(index="epizod", columns="bank", values="ocena_epizodu").round(1)
    ep_pivot = ep_pivot[[c for c in banks if c in ep_pivot.columns]]

    fig4 = go.Figure(go.Heatmap(
        z=ep_pivot.values,
        x=ep_pivot.columns.tolist(),
        y=ep_pivot.index.tolist(),
        colorscale="RdYlGn",
        zmin=1, zmax=10,
        text=ep_pivot.values.round(1),
        texttemplate="%{text}",
        hovertemplate="Bank: %{x}<br>Epizod: %{y}<br>Ocena: %{z:.1f}<extra></extra>",
    ))
    fig4.update_layout(
        height=500, margin=dict(l=20, r=20, t=20, b=20),
        xaxis=dict(title="Bank"),
        yaxis=dict(title="Epizod", autorange="reversed"),
    )
    st.plotly_chart(fig4, use_container_width=True)
