import streamlit as st
import plotly.graph_objects as go
import pandas as pd
import numpy as np


def compute_nps(df):
    if df.empty:
        return 0
    p = (df["ocena_nps"] >= 9).sum()
    d = (df["ocena_nps"] <= 6).sum()
    return round((p - d) / len(df) * 100, 1)


def render_whatif(df_filtered, df_drivers):
    st.markdown("### Symulator Co-jesli")

    col_sel, col_nps = st.columns([2, 3])
    with col_sel:
        banks = sorted(df_drivers["bank"].unique())
        bank = st.selectbox(
            "Wybierz bank do symulacji",
            banks,
            index=banks.index("mBank") if "mBank" in banks else 0,
            key="wif_bank_sel"
        )
    with col_nps:
        df_bank = df_filtered[df_filtered["bank"] == bank]
        current_nps = compute_nps(df_bank)
        n = len(df_bank)
        st.metric(f"Aktualny rNPS {bank}", f"{current_nps:.1f}", help=f"N={n} respondentow")

    st.caption(
        "Sprawdz, o ile wzrosnie rNPS, jesli poprawisz ocene wybranych epizodow. "
        "Model wykorzystuje sile wplywu (impact) z analizy driverow per bank."
    )

    df_d = df_drivers[df_drivers["bank"] == bank].sort_values("wplyw_laczny", ascending=False)
    episodes = df_d["epizod"].tolist()

    col1, col2 = st.columns([1, 2])

    with col1:
        st.markdown("#### Konfiguracja scenariusza")
        mode = st.radio("Tryb symulatora", ["Jeden epizod", "Scenariusz laczony"], key="wif_mode")

        if mode == "Jeden epizod":
            selected_ep = st.selectbox("Wybierz epizod", episodes, key="wif_ep")
            improvement = st.slider("Poprawa oceny epizodu (p.p.)", 1, 20, 5, key="wif_imp")
            scenarios = [(selected_ep, improvement)]
        else:
            st.markdown("Dodaj do 3 epizodow:")
            scenarios = []
            for i in range(3):
                ep = st.selectbox(f"Epizod {i+1}", ["(brak)"] + episodes, key=f"wif_ep_{i}")
                if ep != "(brak)":
                    imp = st.slider(f"Poprawa {i+1} (p.p.)", 1, 20, 5, key=f"wif_imp_{i}")
                    scenarios.append((ep, imp))

    with col2:
        st.markdown("#### Wynik symulacji")

        if not scenarios or df_bank.empty:
            st.info("Wybierz epizod aby zobaczyc wynik.")
            return

        results = []
        total_delta = 0.0
        for ep, imp in scenarios:
            rows = df_d[df_d["epizod"] == ep]
            if rows.empty:
                continue
            row = rows.iloc[0]
            impact = row["wplyw_laczny"]
            avg_score = row["srednia_ocena"]
            delta = round(impact * imp * 2.5, 2)
            total_delta += delta
            results.append({
                "Epizod": ep,
                "Obecna ocena": f"{avg_score:.1f}/10",
                "Poprawa (p.p.)": f"+{imp}",
                "Szacowana delta rNPS": f"+{delta:.1f}",
                "Impact": f"{impact:.3f}",
            })

        new_nps = round(current_nps + total_delta, 1)

        c1, c2, c3 = st.columns(3)
        c1.metric("rNPS obecny", f"{current_nps:.1f}")
        c2.metric("Szacowana zmiana", f"+{total_delta:.1f} pkt")
        c3.metric("rNPS po poprawie", f"{new_nps:.1f}", delta=f"+{total_delta:.1f}")

        ep_labels = [r["Epizod"][:25] + ("..." if len(r["Epizod"]) > 25 else "") for r in results]
        deltas = [float(r["Szacowana delta rNPS"].replace("+", "")) for r in results]

        fig = go.Figure(go.Waterfall(
            orientation="v",
            measure=["absolute"] + ["relative"] * len(results) + ["total"],
            x=["rNPS obecny"] + ep_labels + ["rNPS po poprawie"],
            y=[current_nps] + deltas + [new_nps],
            text=[f"{current_nps:.1f}"] + [f"+{d:.1f}" for d in deltas] + [f"{new_nps:.1f}"],
            textposition="outside",
            connector=dict(line=dict(color="rgba(0,0,0,0.2)")),
            increasing=dict(marker_color="#27ae60"),
            decreasing=dict(marker_color="#e74c3c"),
            totals=dict(marker_color="#2980b9"),
        ))
        fig.update_layout(
            height=360, margin=dict(l=20, r=20, t=30, b=20),
            plot_bgcolor="white", paper_bgcolor="white",
            yaxis=dict(title="rNPS", gridcolor="#f0f0f0"),
            showlegend=False,
        )
        st.plotly_chart(fig, use_container_width=True)
        st.dataframe(pd.DataFrame(results), use_container_width=True, hide_index=True)
        st.caption("Model szacunkowy oparty na regresji liniowej. Rzeczywisty efekt zalezy od skali wdrozenia.")

    # --- Multi-bank comparison ---
    st.markdown("---")
    st.markdown("#### Porownanie potencjalu +5 p.p. — wszystkie banki")
    st.caption("Ktory bank ma najwiekszy potencjal wzrostu rNPS przy tej samej poprawie epizodow?")

    rows_multi = []
    all_banks = sorted(df_drivers["bank"].unique())
    for b in all_banks:
        df_b = df_drivers[df_drivers["bank"] == b]
        top5 = df_b.nlargest(5, "wplyw_laczny")
        delta_total = (top5["wplyw_laczny"] * 5 * 2.5).sum()
        rows_multi.append({"Bank": b, "Potencjal top-5 epizodow (+5 p.p.)": round(delta_total, 2)})

    df_multi = pd.DataFrame(rows_multi).sort_values("Potencjal top-5 epizodow (+5 p.p.)", ascending=True)

    fig2 = go.Figure(go.Bar(
        x=df_multi["Potencjal top-5 epizodow (+5 p.p.)"],
        y=df_multi["Bank"],
        orientation="h",
        marker=dict(
            color=df_multi["Potencjal top-5 epizodow (+5 p.p.)"],
            colorscale="RdYlGn", showscale=False,
        ),
        text=df_multi["Potencjal top-5 epizodow (+5 p.p.)"].apply(lambda x: f"+{x:.1f} pkt"),
        textposition="outside",
    ))
    fig2.update_layout(
        height=340, margin=dict(l=20, r=80, t=20, b=20),
        plot_bgcolor="white", paper_bgcolor="white",
        xaxis=dict(title="Szacowana delta rNPS (top-5 driverow, +5 p.p.)", gridcolor="#f0f0f0"),
    )
    st.plotly_chart(fig2, use_container_width=True)

    # --- Top 10 per selected bank ---
    st.markdown(f"#### Top 10 epizodow wg potencjalu wzrostu rNPS — {bank} (+5 p.p.)")
    df_top = df_d.head(10).copy()
    df_top["delta_5pp"] = df_top["wplyw_laczny"] * 5 * 2.5
    df_top = df_top.sort_values("delta_5pp")

    fig3 = go.Figure(go.Bar(
        x=df_top["delta_5pp"], y=df_top["epizod"], orientation="h",
        marker=dict(color=df_top["delta_5pp"], colorscale="RdYlGn", showscale=False),
        text=df_top["delta_5pp"].apply(lambda x: f"+{x:.2f} pkt NPS"),
        textposition="outside",
    ))
    fig3.update_layout(
        height=380, margin=dict(l=20, r=80, t=20, b=20),
        plot_bgcolor="white", paper_bgcolor="white",
        xaxis=dict(title="Szacowana delta rNPS przy +5 p.p. poprawy epizodu", gridcolor="#f0f0f0"),
    )
    st.plotly_chart(fig3, use_container_width=True)
