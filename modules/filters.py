import streamlit as st


def render_filters(df_respondents, df_ranking):
    st.sidebar.markdown("## 🎛️ Filtry")

    banks = sorted(df_respondents["bank"].unique())
    selected_banks = st.sidebar.multiselect(
        "🏦 Bank", banks, default=["mBank"], key="filter_banks"
    )

    months = sorted(df_respondents["miesiac"].unique())
    selected_months = st.sidebar.multiselect(
        "📅 Miesiąc", months, default=months[-3:], key="filter_months"
    )

    all_ages = sorted(df_respondents["wiek"].unique())
    selected_ages = st.sidebar.multiselect(
        "👤 Wiek", all_ages, default=all_ages, key="filter_ages"
    )

    channels = sorted(df_respondents["kanal"].unique())
    selected_channels = st.sidebar.multiselect(
        "📱 Kanał", channels, default=channels, key="filter_channels"
    )

    relations = sorted(df_respondents["relacja"].unique())
    selected_relations = st.sidebar.multiselect(
        "🔗 Relacja", relations, default=relations, key="filter_relations"
    )

    st.sidebar.markdown("---")
    st.sidebar.caption("Panel analityczny rNPS · mBank 2026")

    # Apply filters
    mask = (
        df_respondents["bank"].isin(selected_banks if selected_banks else banks)
        & df_respondents["miesiac"].isin(selected_months if selected_months else months)
        & df_respondents["wiek"].isin(selected_ages if selected_ages else all_ages)
        & df_respondents["kanal"].isin(selected_channels if selected_channels else channels)
        & df_respondents["relacja"].isin(selected_relations if selected_relations else relations)
    )

    df_filtered = df_respondents[mask]

    mask_ranking = df_ranking["bank"].isin(selected_banks if selected_banks else banks) & \
                   df_ranking["miesiac"].isin(selected_months if selected_months else months)
    df_ranking_filtered = df_ranking[mask_ranking]

    return df_filtered, df_ranking_filtered, {
        "banks": selected_banks or banks,
        "months": selected_months or months,
        "ages": selected_ages or all_ages,
        "channels": selected_channels or channels,
        "relations": selected_relations or relations,
    }
