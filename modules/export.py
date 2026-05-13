import streamlit as st
import pandas as pd
import io


DATA_DICT = {
    "respondent_id": "Unikalny identyfikator respondenta",
    "bank": "Nazwa banku",
    "miesiac": "Miesiąc pomiaru (YYYY-MM)",
    "kwartal": "Kwartał pomiaru",
    "wiek": "Przedział wiekowy respondenta",
    "kanal": "Kanał kontaktu (mobile/web/CC/oddział)",
    "relacja": "Typ relacji z bankiem (główna/dodatkowa)",
    "epizod": "Epizod/moment kontaktu oceniany w badaniu",
    "ocena_nps": "Ocena NPS (0–10, pytanie rekomendacyjne)",
    "ocena_epizodu": "Ocena konkretnego epizodu (1–10)",
    "uzasadnienie_kod": "Zakodowana kategoria uzasadnienia NPS",
}

DRIVER_DICT = {
    "epizod": "Nazwa epizodu",
    "wplyw_bezposredni": "Współczynnik wpływu bezpośredniego na rNPS",
    "wplyw_posredni": "Współczynnik wpływu pośredniego na rNPS",
    "wplyw_laczny": "Łączna siła wpływu na rNPS (bezpośredni + pośredni)",
    "incydencja": "Odsetek klientów mających kontakt z tym epizodem",
    "srednia_ocena": "Średnia ocena epizodu (1–10)",
    "potencjal_poprawy": "Szacowany potencjał wzrostu rNPS przy poprawie epizodu",
    "rank": "Pozycja w rankingu driverów",
}


def to_excel_bytes(dfs_dict):
    buf = io.BytesIO()
    with pd.ExcelWriter(buf, engine="xlsxwriter") as writer:
        for sheet_name, df in dfs_dict.items():
            df.to_excel(writer, sheet_name=sheet_name[:31], index=False)
            ws = writer.sheets[sheet_name[:31]]
            for i, col in enumerate(df.columns):
                ws.set_column(i, i, max(len(str(col)) + 4, 14))
    return buf.getvalue()


def render_export(df_respondents, df_drivers, df_ranking):
    st.markdown("### 📤 Dane surowe & eksport")
    st.caption("Dane spełniają wymogi briefu: indywidualne rekordy respondentów, gotowe do importu w SQL Server / Power BI / Pandas.")

    tab_resp, tab_drivers, tab_ranking, tab_dict = st.tabs(
        ["Respondenci", "Drivery", "Ranking miesięczny", "Data Dictionary"]
    )

    with tab_resp:
        st.markdown(f"**Rekordów:** {len(df_respondents):,} &nbsp;|&nbsp; **Kolumny:** {len(df_respondents.columns)}")
        st.dataframe(df_respondents.head(200), use_container_width=True, hide_index=True)
        st.info("Podgląd: pierwsze 200 wierszy. Eksport zawiera pełny zbiór.")

        col1, col2 = st.columns(2)
        with col1:
            csv = df_respondents.to_csv(index=False).encode("utf-8")
            st.download_button(
                "⬇️ Pobierz respondentów (CSV)",
                data=csv,
                file_name="nps_respondenci.csv",
                mime="text/csv",
                use_container_width=True,
            )
        with col2:
            xlsx = to_excel_bytes({"Respondenci": df_respondents})
            st.download_button(
                "⬇️ Pobierz respondentów (XLSX)",
                data=xlsx,
                file_name="nps_respondenci.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                use_container_width=True,
            )

    with tab_drivers:
        st.dataframe(df_drivers, use_container_width=True, hide_index=True)
        col1, col2 = st.columns(2)
        with col1:
            csv = df_drivers.to_csv(index=False).encode("utf-8")
            st.download_button("⬇️ Pobierz drivery (CSV)", csv, "nps_drivery.csv", "text/csv", use_container_width=True)
        with col2:
            xlsx = to_excel_bytes({"Drivery": df_drivers})
            st.download_button("⬇️ Pobierz drivery (XLSX)", xlsx, "nps_drivery.xlsx",
                               "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                               use_container_width=True)

    with tab_ranking:
        st.dataframe(df_ranking, use_container_width=True, hide_index=True)
        col1, col2 = st.columns(2)
        with col1:
            csv = df_ranking.to_csv(index=False).encode("utf-8")
            st.download_button("⬇️ Pobierz ranking (CSV)", csv, "nps_ranking.csv", "text/csv", use_container_width=True)
        with col2:
            xlsx_all = to_excel_bytes({
                "Respondenci": df_respondents,
                "Drivery": df_drivers,
                "Ranking": df_ranking,
            })
            st.download_button("⬇️ Pobierz wszystko (XLSX)", xlsx_all, "nps_pelny_raport.xlsx",
                               "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                               use_container_width=True)

    with tab_dict:
        st.markdown("#### 📖 Słownik pól (Data Dictionary)")
        st.markdown("**Tabela: Respondenci**")
        st.dataframe(
            pd.DataFrame(list(DATA_DICT.items()), columns=["Pole", "Opis"]),
            use_container_width=True, hide_index=True
        )
        st.markdown("**Tabela: Drivery NPS**")
        st.dataframe(
            pd.DataFrame(list(DRIVER_DICT.items()), columns=["Pole", "Opis"]),
            use_container_width=True, hide_index=True
        )
        st.info("Dane eksportowane w formacie zgodnym z wymogami briefu: CSV/XLSX, dane niezagregowane, gotowe do Power BI / SQL Server / Python Pandas.")
