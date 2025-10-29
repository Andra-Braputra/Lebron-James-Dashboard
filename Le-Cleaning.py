import pandas as pd
import numpy as np
import os
import sys

def clean_player_data(player_name, file_paths):
    mandatory_keys = ['adv', 'pg', 'totals']
    for key in mandatory_keys:
        filepath = file_paths.get(key)
        if not filepath or not os.path.exists(filepath):
            return pd.DataFrame()

    try:
        df_adv = pd.read_csv(file_paths["adv"])
        df_pg = pd.read_csv(file_paths["pg"])
        df_totals = pd.read_csv(file_paths["totals"])

        cleaned_dfs = [
            (df_pg, 'Per Game', 'Regular Season'),
            (df_totals, 'Totals', 'Regular Season'),
            (df_adv, 'Advanced', 'Regular Season')
        ]

        playoff_file = file_paths.get("playoff")
        if playoff_file and os.path.exists(playoff_file):
            df_playoff = pd.read_csv(playoff_file)
            cleaned_dfs.append((df_playoff, 'Per Game', 'Playoffs'))

        id_cols = ['Player_Name', 'Season', 'Age', 'Team', 'Pos', 'Data_Scope', 'Game_Type']
        result_dfs = []

        for df, scope, gtype in cleaned_dfs:
            df_clean = df.copy()
            df_clean = df_clean.dropna(subset=['Age'])
            df_clean = df_clean[df_clean['Team'] != 'TOT']
            df_clean['Age'] = df_clean['Age'].astype(int)
            df_clean['Data_Scope'] = scope
            df_clean['Game_Type'] = gtype
            df_clean['Player_Name'] = player_name
            result_dfs.append(df_clean)

        df_combined = pd.concat(result_dfs, ignore_index=True, sort=False)
        df_combined = df_combined.drop(columns=['Lg', 'Awards'], errors='ignore')

        stat_cols = [col for col in df_combined.columns if col not in id_cols]
        for col in stat_cols:
            df_combined[col] = pd.to_numeric(df_combined[col], errors='coerce')
        df_combined = df_combined.fillna(0)

        pct_cols_to_multiply = ['FG%', '3P%', '2P%', 'eFG%', 'FT%', 'TS%', '3PAr', 'FTr']
        for col in pct_cols_to_multiply:
            if col in df_combined.columns:
                df_combined[col] = df_combined[col].apply(lambda x: x * 100 if x != 0 else 0)

        return df_combined
    except Exception:
        return pd.DataFrame()


def main():
    players_to_process = [
        {
            "name": "LeBron James",
            "files": {
                "adv": "LebronAdvanceStat.csv",
                "pg": "LebronPerGameStat.csv",
                "playoff": "LebronPlayoffsStat.csv",
                "totals": "LebronTotals.csv"
            }
        },
        {
            "name": "Dirk Nowitzki",
            "files": {
                "adv": "NowitzkiAdvanceStat.csv",
                "pg": "NowitzkiPergameStat.csv",
                "playoff": None,
                "totals": "NowitzkiTotals.csv"
            }
        },
        {
            "name": "Robert Parish",
            "files": {
                "adv": "ParishAdvanceStat.csv",
                "pg": "ParishPergameStat.csv",
                "playoff": None,
                "totals": "ParishTotals.csv"
            }
        },
        {
            "name": "Michael Jordan",
            "files": {
                "adv": "JordanAdvanceStat.csv",
                "pg": "JordanPerGameStat.csv",
                "playoff": "JordanPlayoffsStat.csv",
                "totals": "JordanTotals.csv"
            }
        },
        {
            "name": "Vince Carter",
            "files": {
                "adv": "CarterAdvanceStat.csv",
                "pg": "CarterPergameStat.csv",
                "playoff": None,
                "totals": "CarterTotals.csv"
            }
        },
        {
            "name": "Kevin Garnett",
            "files": {
                "adv": "GarnettAdvanceStat.csv",
                "pg": "GarnettPerGameStat.csv",
                "playoff": None,
                "totals": "GarnettTotals.csv"
            }
        },
    ]

    all_dfs = []
    for player in players_to_process:
        df = clean_player_data(player["name"], player["files"])
        if not df.empty:
            all_dfs.append(df)

    if not all_dfs:
        sys.exit(1)

    master_df = pd.concat(all_dfs, ignore_index=True, sort=False)
    master_df.to_excel("Master_Stats_Combined.xlsx", index=False, engine='openpyxl')


if __name__ == "__main__":
    main()
