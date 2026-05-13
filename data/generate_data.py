"""
Generator danych demonstracyjnych NPS — profile per bank.
"""
import pandas as pd
import numpy as np
import os

EPISODES = [
    "Onboarding / otwarcie konta",
    "Logowanie / autoryzacja",
    "Przelewy krajowe",
    "Przelewy zagraniczne",
    "Obsługa czatu",
    "Infolinia (CC)",
    "Aplikacja mobilna (UX)",
    "Serwis www",
    "Oddzial / placowka",
    "Karta debetowa",
    "Kredyt / pozyczka",
    "Lokaty / oszczednosci",
    "Limity transakcyjne",
    "Rozwiazywanie problemow",
    "Powiadomienia / alerty",
    "Retencja / oferta zatrzymania",
]

BANKS = ["mBank", "ING", "PKO BP", "Pekao SA", "Santander", "Millennium", "Alior", "Revolut"]
CHANNELS = ["mobile", "web", "CC", "oddzial"]
AGE_GROUPS = ["15-18", "18-20", "21-27", "28-40", "40+"]
RELATION_TYPES = ["glowna", "dodatkowa"]
MONTHS = pd.date_range("2025-01-01", "2025-12-01", freq="MS")
INCOME_GROUPS = ["<7k netto", "7-10k netto", "10-15k netto", ">15k netto"]
CITY_SIZES = ["wies", "miasto <50k", "miasto 50-200k", "miasto >200k"]
EDU_LEVELS = ["podstawowe", "srednie", "wyzsze"]
WORK_STATUS = ["pracownik etatowy", "wlasna dzialalnosc", "student", "emerytura/renta", "inne"]

BANK_PROFILES = {
    "mBank": {
        "base_nps": 38, "trend": 0.4,
        "channel_mix": [0.60, 0.22, 0.10, 0.08],
        "age_mix":     [0.04, 0.08, 0.25, 0.38, 0.25],
        "reason_mix":  [0.18, 0.30, 0.18, 0.12, 0.12, 0.10],
        "episode_scores": [7.8, 8.2, 8.5, 7.1, 7.0, 6.2, 8.3, 7.6, 6.5, 8.0, 6.8, 6.3, 5.9, 5.8, 7.4, 5.5],
        "episode_impacts":   [0.22, 0.15, 0.18, 0.12, 0.28, 0.20, 0.38, 0.20, 0.10, 0.16, 0.24, 0.18, 0.30, 0.35, 0.14, 0.40],
        "episode_incidence": [0.12, 0.72, 0.68, 0.22, 0.38, 0.25, 0.75, 0.48, 0.10, 0.60, 0.28, 0.32, 0.20, 0.18, 0.55, 0.08],
    },
    "ING": {
        "base_nps": 42, "trend": 0.2,
        "channel_mix": [0.55, 0.25, 0.12, 0.08],
        "age_mix":     [0.04, 0.07, 0.22, 0.40, 0.27],
        "reason_mix":  [0.20, 0.25, 0.22, 0.13, 0.12, 0.08],
        "episode_scores": [8.0, 8.4, 8.6, 7.5, 7.5, 7.2, 8.1, 7.8, 7.0, 8.2, 7.2, 7.0, 6.8, 6.8, 7.6, 6.5],
        "episode_impacts":   [0.20, 0.14, 0.16, 0.10, 0.30, 0.25, 0.32, 0.22, 0.15, 0.14, 0.22, 0.20, 0.25, 0.33, 0.12, 0.35],
        "episode_incidence": [0.10, 0.70, 0.65, 0.20, 0.35, 0.28, 0.70, 0.50, 0.15, 0.58, 0.25, 0.35, 0.18, 0.20, 0.52, 0.07],
    },
    "PKO BP": {
        "base_nps": 22, "trend": 0.3,
        "channel_mix": [0.38, 0.20, 0.15, 0.27],
        "age_mix":     [0.03, 0.05, 0.15, 0.35, 0.42],
        "reason_mix":  [0.30, 0.15, 0.25, 0.10, 0.12, 0.08],
        "episode_scores": [6.5, 7.0, 7.8, 6.0, 5.5, 5.8, 5.8, 6.2, 7.5, 7.5, 6.5, 6.8, 6.2, 5.5, 6.0, 5.2],
        "episode_impacts":   [0.18, 0.12, 0.15, 0.08, 0.22, 0.20, 0.28, 0.18, 0.30, 0.12, 0.20, 0.15, 0.22, 0.35, 0.10, 0.30],
        "episode_incidence": [0.08, 0.60, 0.65, 0.12, 0.20, 0.35, 0.52, 0.38, 0.40, 0.55, 0.30, 0.38, 0.22, 0.25, 0.40, 0.10],
    },
    "Pekao SA": {
        "base_nps": 18, "trend": 0.1,
        "channel_mix": [0.35, 0.22, 0.15, 0.28],
        "age_mix":     [0.02, 0.04, 0.14, 0.34, 0.46],
        "reason_mix":  [0.28, 0.12, 0.28, 0.08, 0.14, 0.10],
        "episode_scores": [6.2, 6.8, 7.5, 5.8, 5.2, 5.5, 5.5, 5.8, 7.2, 7.0, 6.0, 6.5, 5.8, 5.2, 5.8, 4.8],
        "episode_impacts":   [0.16, 0.10, 0.14, 0.08, 0.20, 0.22, 0.30, 0.16, 0.28, 0.12, 0.18, 0.14, 0.20, 0.38, 0.08, 0.32],
        "episode_incidence": [0.06, 0.58, 0.60, 0.10, 0.15, 0.38, 0.45, 0.35, 0.42, 0.52, 0.28, 0.40, 0.20, 0.28, 0.38, 0.12],
    },
    "Santander": {
        "base_nps": 28, "trend": -0.2,
        "channel_mix": [0.48, 0.22, 0.15, 0.15],
        "age_mix":     [0.03, 0.06, 0.18, 0.38, 0.35],
        "reason_mix":  [0.25, 0.20, 0.22, 0.10, 0.14, 0.09],
        "episode_scores": [7.0, 7.5, 7.8, 6.8, 6.5, 6.0, 7.0, 6.8, 7.2, 7.6, 6.5, 6.0, 5.8, 5.5, 6.8, 5.0],
        "episode_impacts":   [0.18, 0.13, 0.15, 0.14, 0.25, 0.22, 0.30, 0.18, 0.22, 0.15, 0.25, 0.18, 0.28, 0.36, 0.12, 0.38],
        "episode_incidence": [0.09, 0.62, 0.60, 0.18, 0.28, 0.30, 0.62, 0.42, 0.28, 0.55, 0.32, 0.30, 0.22, 0.25, 0.45, 0.10],
    },
    "Millennium": {
        "base_nps": 31, "trend": 0.5,
        "channel_mix": [0.58, 0.22, 0.12, 0.08],
        "age_mix":     [0.05, 0.09, 0.26, 0.38, 0.22],
        "reason_mix":  [0.20, 0.28, 0.18, 0.14, 0.12, 0.08],
        "episode_scores": [7.5, 8.0, 8.2, 6.8, 7.2, 6.5, 8.0, 7.4, 6.8, 7.8, 6.8, 6.5, 6.2, 6.0, 7.2, 5.8],
        "episode_impacts":   [0.20, 0.14, 0.16, 0.10, 0.28, 0.20, 0.36, 0.20, 0.12, 0.15, 0.22, 0.18, 0.28, 0.34, 0.13, 0.36],
        "episode_incidence": [0.11, 0.68, 0.65, 0.20, 0.35, 0.25, 0.72, 0.46, 0.12, 0.58, 0.28, 0.32, 0.20, 0.20, 0.52, 0.08],
    },
    "Alior": {
        "base_nps": 20, "trend": -0.1,
        "channel_mix": [0.42, 0.25, 0.18, 0.15],
        "age_mix":     [0.04, 0.07, 0.20, 0.38, 0.31],
        "reason_mix":  [0.32, 0.18, 0.22, 0.10, 0.12, 0.06],
        "episode_scores": [6.8, 7.2, 7.5, 5.8, 5.8, 5.5, 6.5, 6.2, 6.8, 7.2, 7.0, 6.2, 5.5, 5.0, 6.0, 4.8],
        "episode_impacts":   [0.15, 0.10, 0.12, 0.08, 0.22, 0.20, 0.28, 0.15, 0.20, 0.12, 0.18, 0.15, 0.25, 0.38, 0.10, 0.35],
        "episode_incidence": [0.09, 0.60, 0.60, 0.12, 0.22, 0.32, 0.55, 0.40, 0.30, 0.52, 0.38, 0.30, 0.22, 0.28, 0.42, 0.12],
    },
    "Revolut": {
        "base_nps": 55, "trend": 0.3,
        "channel_mix": [0.88, 0.10, 0.02, 0.00],
        "age_mix":     [0.08, 0.15, 0.40, 0.28, 0.09],
        "reason_mix":  [0.15, 0.35, 0.12, 0.20, 0.12, 0.06],
        "episode_scores": [9.0, 9.2, 9.0, 9.3, 7.8, 5.0, 9.5, 7.5, 2.0, 8.8, 6.5, 7.8, 8.2, 6.5, 8.8, 7.0],
        "episode_impacts":   [0.30, 0.18, 0.20, 0.38, 0.35, 0.10, 0.42, 0.12, 0.02, 0.20, 0.18, 0.22, 0.28, 0.32, 0.22, 0.28],
        "episode_incidence": [0.18, 0.85, 0.72, 0.55, 0.42, 0.05, 0.90, 0.22, 0.01, 0.72, 0.15, 0.30, 0.25, 0.20, 0.80, 0.10],
    },
}


def generate_respondents(n=12000):
    rows = []
    bank_probs = [0.22, 0.14, 0.16, 0.12, 0.10, 0.10, 0.09, 0.07]
    rng = np.random.default_rng(42)

    for i in range(n):
        bank = rng.choice(BANKS, p=bank_probs)
        profile = BANK_PROFILES[bank]

        age = rng.choice(AGE_GROUPS, p=profile["age_mix"])
        channel = rng.choice(CHANNELS, p=profile["channel_mix"])
        relation = rng.choice(RELATION_TYPES, p=[0.72, 0.28])
        month = pd.Timestamp(rng.choice(MONTHS))
        ep_idx = rng.integers(0, len(EPISODES))
        episode = EPISODES[ep_idx]

        ep_mean = profile["episode_scores"][ep_idx]
        ocena_ep = float(np.clip(rng.normal(ep_mean, 1.2), 1, 10))

        base_nps_val = profile["base_nps"] / 10 + 5
        month_offset = (month.month - 1) * profile["trend"] / 10
        nps_raw = int(np.clip(rng.normal(base_nps_val * 0.6 + ocena_ep * 0.4 + month_offset, 1.8), 0, 10))

        reason = rng.choice(
            ["cena/oplaty", "UX/aplikacja", "obsluga klienta", "szybkosc", "oferta produktowa", "zaufanie"],
            p=profile["reason_mix"]
        )

        rows.append({
            "respondent_id": i + 1,
            "bank": bank,
            "miesiac": month.strftime("%Y-%m"),
            "kwartal": f"Q{(month.month-1)//3+1} {month.year}",
            "wiek": age,
            "kanal": channel,
            "relacja": relation,
            "epizod": episode,
            "ocena_nps": nps_raw,
            "ocena_epizodu": round(ocena_ep, 1),
            "uzasadnienie_kod": reason,
            "dochod": rng.choice(INCOME_GROUPS, p=[0.25, 0.35, 0.28, 0.12]),
            "miasto": rng.choice(CITY_SIZES, p=[0.20, 0.18, 0.28, 0.34]),
            "wyksztalcenie": rng.choice(EDU_LEVELS, p=[0.10, 0.35, 0.55]),
            "stan_zawodowy": rng.choice(WORK_STATUS, p=[0.52, 0.18, 0.12, 0.10, 0.08]),
        })
    return pd.DataFrame(rows)


def generate_driver_table():
    rows = []
    rng = np.random.default_rng(7)
    for bank in BANKS:
        profile = BANK_PROFILES[bank]
        for idx, ep in enumerate(EPISODES):
            impact = float(np.clip(rng.normal(profile["episode_impacts"][idx], 0.02), 0.01, 0.50))
            incidence = float(np.clip(rng.normal(profile["episode_incidence"][idx], 0.03), 0.01, 0.95))
            avg_score = float(np.clip(rng.normal(profile["episode_scores"][idx], 0.3), 1, 10))
            indirect = impact * float(rng.uniform(0.20, 0.45))
            total = impact + indirect
            potential = max((9.0 - avg_score) * impact, 0)
            rows.append({
                "bank": bank,
                "epizod": ep,
                "wplyw_bezposredni": round(impact, 3),
                "wplyw_posredni": round(indirect, 3),
                "wplyw_laczny": round(total, 3),
                "incydencja": round(incidence, 3),
                "srednia_ocena": round(avg_score, 1),
                "potencjal_poprawy": round(potential, 3),
            })
    df = pd.DataFrame(rows)
    df["rank"] = df.groupby("bank")["wplyw_laczny"].rank(ascending=False, method="min").astype(int)
    return df.sort_values(["bank", "rank"]).reset_index(drop=True)


def generate_monthly_ranking():
    rng = np.random.default_rng(99)
    rows = []
    for month in MONTHS:
        for bank in BANKS:
            profile = BANK_PROFILES[bank]
            trend_offset = (month.month - 1) * profile["trend"]
            nps = int(profile["base_nps"] + trend_offset + rng.normal(0, 2.5))
            prom = round(float(np.clip(rng.normal(0.45 + nps/200, 0.05), 0.30, 0.80)), 3)
            det = round(float(np.clip(rng.normal(0.20 - nps/200, 0.04), 0.05, 0.45)), 3)
            pas = round(max(0, 1 - prom - det), 3)
            rows.append({
                "miesiac": month.strftime("%Y-%m"),
                "bank": bank,
                "nps": nps,
                "promotorzy_pct": prom,
                "pasywni_pct": pas,
                "krytycy_pct": det,
                "n_respondentow": int(rng.integers(230, 280)),
            })
    return pd.DataFrame(rows)


if __name__ == "__main__":
    out = os.path.dirname(__file__)
    print("Generowanie respondentow (12 000)...")
    df_r = generate_respondents(12000)
    df_r.to_csv(os.path.join(out, "respondents.csv"), index=False)
    print(f"  {len(df_r)} rekordow | banki: {df_r['bank'].value_counts().to_dict()}")
    print("Generowanie driverow per bank...")
    df_d = generate_driver_table()
    df_d.to_csv(os.path.join(out, "drivers.csv"), index=False)
    print(f"  {len(df_d)} wierszy ({len(BANKS)} banki x {len(EPISODES)} epizodow)")
    print("Generowanie rankingu miesiecznego...")
    df_rk = generate_monthly_ranking()
    df_rk.to_csv(os.path.join(out, "monthly_ranking.csv"), index=False)
    print(f"  {len(df_rk)} wierszy")
    print("Gotowe!")
