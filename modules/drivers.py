import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import numpy as np


def render_drivers(df_drivers):
    st.markdown("### Ranking driverow NPS")

    # Bank selector + multi-bank comparison toggle
    col_a, col_b = st.columns([2, 2])
    with col_a:
        banks = sorted(df_drivers["bank"].unique())
        bank = st.selectbox(
            "Wybierz bank",
            banks,
            index=banks.index("mBank") if "mBank" in banks else 0,
            key="drv_bank_sel"
        )
    with col_b:
        compare_mode = st.checkbox("Porownaj z innym bankiem", key="drv_compare")
        if compare_mode:
            other_banks = [b for b in banks if b != bank]
            bank2 = st.selectbox("Drugi bank", other_banks, key="drv_bank2")

    df_d = df_drivers[df_drivers["bank"] == bank].copy().sort_values("wplyw_laczny", ascending=False).reset_index(drop=True)
    df_d["rank"] = df_d.index + 1

    # KPI strip
    top1 = df_d.iloc[0]
    top_pot = df_d.nlargest(1, "potencjal_poprawy").iloc[0]
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Największy wplyw", top1["epizod"][:28], f"impact={top1['wplyw_laczny']:.3f}")
    c2.metric("Największy potencjal", top_pot["epizod"][:28], f"pot.={top_pot['potencjal_poprawy']:.3f}")
    c3.metric("Najslabszy epizod", df_d.nsmallest(1, "srednia_ocena").iloc[0]["epizod"][:28],
              f"ocena={df_d['srednia_ocena'].min():.1f}")
    c4.metric("Sr. wplyw laczny", f"{df_d['wplyw_laczny'].mean():.3f}")

    st.markdown("---")

    if compare_mode:
        df_d2 = df_drivers[df_drivers["bank"] == bank2].copy()

        # Side-by-side impact bar
        df_merged = df_d[["epizod", "wplyw_laczny", "srednia_ocena"]].merge(
            df_d2[["epizod", "wplyw_laczny", "srednia_ocena"]],
            on="epizod", suffixes=(f" {bank}", f" {bank2}")
        ).sort_values(f"wplyw_laczny {bank}", ascending=True)

        fig_cmp = go.Figure()
        fig_cmp.add_trace(go.Bar(
            name=bank, x=df_merged[f"wplyw_laczny {bank}"], y=df_merged["epizod"],
            orientation="h", marker_color="#e74c3c", opacity=0.85,
        ))
        fig_cmp.add_trace(go.Bar(
            name=bank2, x=df_merged[f"wplyw_laczny {bank2}"], y=df_merged["epizod"],
            orientation="h", marker_color="#2980b9", opacity=0.85,
        ))
        fig_cmp.update_layout(
            barmode="group", height=520,
            margin=dict(l=20, r=20, t=20, b=20),
            plot_bgcolor="white", paper_bgcolor="white",
            legend=dict(orientation="h", y=-0.12, x=0.5, xanchor="center"),
            xaxis=dict(title="Wplyw laczny na rNPS", gridcolor="#f0f0f0"),
        )
        st.plotly_chart(fig_cmp, use_container_width=True)

        # Score comparison
        st.markdown("#### Oceny epizodow — porownanie")
        df_merged_score = df_merged.sort_values(f"wplyw_laczny {bank}", ascending=False)
        df_merged_score["Delta oceny"] = (df_merged_score[f"srednia_ocena {bank}"] - df_merged_score[f"srednia_ocena {bank2}"]).round(1)
        st.dataframe(
            df_merged_score[["epizod", f"wplyw_laczny {bank}", f"wplyw_laczny {bank2}",
                             f"srednia_ocena {bank}", f"srednia_ocena {bank2}", "Delta oceny"]]
            .rename(columns={
                "epizod": "Epizod",
                f"wplyw_laczny {bank}": f"Impact {bank}",
                f"wplyw_laczny {bank2}": f"Impact {bank2}",
                f"srednia_ocena {bank}": f"Ocena {bank}",
                f"srednia_ocena {bank2}": f"Ocena {bank2}",
            })
            .style.background_gradient(subset=["Delta oceny"], cmap="RdYlGn"),
            use_container_width=True, hide_index=True
        )
    else:
        # Single bank: stacked direct/indirect bar
        df_sorted = df_d.sort_values("wplyw_laczny", ascending=True)
        fig = go.Figure()
        fig.add_trace(go.Bar(
            name="Wplyw bezposredni", x=df_sorted["wplyw_bezposredni"], y=df_sorted["epizod"],
            orientation="h", marker_color="#2980b9",
            text=df_sorted["wplyw_bezposredni"].apply(lambda v: f"{v:.3f}"),
            textposition="inside", insidetextanchor="middle",
        ))
        fig.add_trace(go.Bar(
            name="Wplyw posredni", x=df_sorted["wplyw_posredni"], y=df_sorted["epizod"],
            orientation="h", marker_color="#85c1e9",
            text=df_sorted["wplyw_posredni"].apply(lambda v: f"{v:.3f}"),
            textposition="inside", insidetextanchor="middle",
        ))
        fig.update_layout(
            barmode="stack", height=520,
            margin=dict(l=20, r=40, t=20, b=20),
            plot_bgcolor="white", paper_bgcolor="white",
            legend=dict(orientation="h", y=-0.12, x=0.5, xanchor="center"),
            xaxis=dict(title="Sila wplywu na rNPS", gridcolor="#f0f0f0"),
        )
        st.plotly_chart(fig, use_container_width=True)

        # Score vs impact
        st.markdown("#### Ocena epizodu vs sila wplywu — luki jakosciowe")
        fig2 = px.scatter(
            df_d, x="srednia_ocena", y="wplyw_laczny",
            size="potencjal_poprawy", color="potencjal_poprawy",
            color_continuous_scale="RdYlGn_r", text="epizod",
            labels={"srednia_ocena": "Srednia ocena (1-10)", "wplyw_laczny": "Wplyw laczny na rNPS"},
        )
        fig2.update_traces(textposition="top center", textfont_size=9)
        fig2.add_vline(x=df_d["srednia_ocena"].median(), line_dash="dash", line_color="gray", opacity=0.4)
        fig2.add_hline(y=df_d["wplyw_laczny"].median(), line_dash="dash", line_color="gray", opacity=0.4)
        fig2.update_layout(
            height=460, margin=dict(l=20, r=20, t=20, b=20),
            plot_bgcolor="white", paper_bgcolor="white", coloraxis_showscale=False,
        )
        st.plotly_chart(fig2, use_container_width=True)

    # Full table always shown
    st.markdown("#### Pelna tabela driverow")
    disp = df_d[["rank", "epizod", "wplyw_bezposredni", "wplyw_posredni",
                 "wplyw_laczny", "incydencja", "srednia_ocena", "potencjal_poprawy"]].copy()
    disp.columns = ["#", "Epizod", "Wplyw bezp.", "Wplyw posred.", "Wplyw laczny",
                    "Incydencja", "Sr. ocena", "Potencjal"]
    st.dataframe(
        disp.style
        .background_gradient(subset=["Wplyw laczny", "Potencjal"], cmap="RdYlGn")
        .background_gradient(subset=["Sr. ocena"], cmap="RdYlGn")
        .format({"Wplyw bezp.": "{:.3f}", "Wplyw posred.": "{:.3f}", "Wplyw laczny": "{:.3f}",
                 "Incydencja": "{:.1%}", "Sr. ocena": "{:.1f}", "Potencjal": "{:.3f}"}),
        use_container_width=True, hide_index=True,
    )
