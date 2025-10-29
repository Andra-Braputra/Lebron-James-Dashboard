import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
import numpy as np
import plotly.io as pio # 1. Impor Plotly IO

# 2. Atur template default ke 'plotly_dark' untuk SEMUA chart
pio.templates.default = "plotly_dark"

# 3. Definisikan palet warna yang cerah untuk tema gelap
TEAM_COLORS_DARK = {
    'CLE': '#FFB81C',  # Cavaliers Gold (lebih cerah)
    'MIA': '#E03A3E',  # Heat Red (cerah)
    'LAL': '#FDB927'   # Lakers Gold (lebih cerah dari ungu)
}

# Palet warna untuk perbandingan legenda
LEGEND_COLORS_DARK = {
    'Michael Jordan': '#CE1141', # Bulls Red (sudah cerah)
    'LeBron James': '#FDB927'   # Lakers Gold (menggantikan ungu tua)
}


st.set_page_config(page_title="NBA Legends Dashboard", page_icon="🏀", layout="wide")

master_file = "Master_Stats_Combined.xlsx" 

@st.cache_data
def load_data_from_excel():
    master_df = pd.read_excel(master_file, engine='openpyxl')
    
    master_df = master_df.rename(columns={'Player_Name': 'Player'})
        
    master_df = master_df[master_df['Data_Scope'] != 'Totals'].copy()
    
    master_df['StatType'] = master_df['Data_Scope']
    master_df.loc[master_df['Game_Type'] == 'Playoffs', 'StatType'] = 'Playoffs'
    
    df_per_game = master_df[master_df['StatType'] == 'Per Game'].copy()
    df_advanced = master_df[master_df['StatType'] == 'Advanced'].copy()
    df_playoffs = master_df[master_df['StatType'] == 'Playoffs'].copy()

    df_season = df_per_game.copy()
    
    keys = ['Player', 'Season', 'Team', 'Age', 'Pos']
    merge_keys = [k for k in keys if k in df_season.columns and k in df_advanced.columns]

    df_season = df_season.set_index(merge_keys)
    df_advanced_indexed = df_advanced.set_index(merge_keys)

    advanced_stat_columns = [
        'PER', 'TS%', '3PAr', 'FTr', 'ORB%', 'DRB%', 'TRB%', 'AST%', 
        'STL%', 'BLK%', 'TOV%', 'USG%', 'OWS', 'DWS', 'WS', 
        'WS/48', 'OBPM', 'DBPM', 'BPM', 'VORP'
    ]
    
    cols_to_update = [col for col in advanced_stat_columns if col in df_advanced_indexed.columns]
    df_season.update(df_advanced_indexed[cols_to_update])
    df_season = df_season.reset_index()

    numeric_cols = df_season.select_dtypes(include=[np.number]).columns
    df_season[numeric_cols] = df_season[numeric_cols].fillna(0)

    playoff_numeric_cols = df_playoffs.select_dtypes(include=[np.number]).columns
    df_playoffs[playoff_numeric_cols] = df_playoffs[playoff_numeric_cols].fillna(0)

    def season_to_year(s):
        if pd.isna(s):
            return np.nan
        if isinstance(s, (int, float)):
            return int(s)
        left = str(s).split('-')[0]
        return int(left)

    df_season['Year'] = df_season['Season'].apply(season_to_year)
    df_season = df_season[df_season['Year'].notna()].copy()

    df_playoffs['Year'] = df_playoffs['Season'].apply(season_to_year)
    df_playoffs = df_playoffs[df_playoffs['Year'].notna()].copy()

    if 'Champion' not in df_season.columns:
        df_season['Champion'] = 0
        lebron_champ_seasons = ['2011-12', '2012-13', '2015-16', '2019-20']
        df_season.loc[(df_season['Player'] == 'LeBron James') & (df_season['Season'].isin(lebron_champ_seasons)), 'Champion'] = 1
        jordan_champ_seasons = ['1990-91', '1991-92', '1992-93', '1995-96', '1996-97', '1997-98']
        df_season.loc[(df_season['Player'] == 'Michael Jordan') & (df_season['Season'].isin(jordan_champ_seasons)), 'Champion'] = 1
    else:
        df_season['Champion'] = df_season['Champion'].fillna(0).astype(int)

    df_season['Age'] = pd.to_numeric(df_season['Age'], errors='coerce').fillna(0).astype(int)

    return df_season, df_playoffs

df_season, df_playoffs = load_data_from_excel()

df_lebron_season = df_season[df_season['Player'] == 'LeBron James'].copy()

st.sidebar.image("LebronHead.png", width=150)
st.sidebar.title("UTS Visualisasi Data")
st.sidebar.markdown("##### Analisis Karier LeBron James")

selected_tab = st.sidebar.pills(
    "Segments",
    options=[
        "LeBron: Journey & Legacy",
        "LeBron: Peak Performance",
        "Legends Compared (MJ vs LBJ)",
        "Endurance & Longevity",
    ],
    default="LeBron: Journey & Legacy",
    width='stretch'
)

st.sidebar.markdown("---")
st.sidebar.markdown("**Andra Braputra Akbar Saleh**")
st.sidebar.markdown("2310817210001")

def safe_max(series, default=0):
    return series.max()

def safe_idxmax(series):
    return series.idxmax()

def safe_mean(series):
    return series.mean()

def safe_mean_df(df, col):
    return df[col].mean()

GLOSSARY_DEFINITIONS = {
    'PER': "**PER (Player Efficiency Rating):** Satu angka yang merangkum kontribusi pemain per-menit. Rata-rata liga = 15.",
    'WS': "**WS (Win Shares):** Estimasi jumlah *kemenangan* yang disumbangkan seorang pemain untuk timnya.",
    'WS/48': "**WS/48 (Win Shares per 48 Minutes):** Win Shares yang dinormalisasi per 48 menit. Rata-rata liga = .100.",
    'VORP': "**VORP (Value Over Replacement Player):** Nilai total pemain di atas pemain level 'pengganti'. 0.0 = level pengganti.",
    'TS%': "**TS% (True Shooting %):** Efisiensi tembakan yang memperhitungkan 2P, 3P, dan *free throw* (FT). 60%+ = elit.",
    'USG%': "**USG% (Usage %):** Persentase penguasaan bola tim yang 'digunakan' oleh pemain saat di lapangan. 30%+ = bintang utama.",
    'BPM': "**BPM (Box Plus-Minus):** Estimasi poin yang disumbangkan pemain di atas rata-rata liga per 100 penguasaan bola. 0.0 = rata-rata.",
    'PTS': "**PTS:** Poin per game (rata-rata poin per pertandingan).",
    'AST': "**AST:** Assist per game (rata-rata assist per pertandingan).",
    'TRB': "**TRB:** Total Rebound per game (rata-rata rebound per pertandingan).",
    'MP': "**MP:** Menit bermain per game (rata-rata menit bermain per pertandingan).",
    'G': "**G:** Jumlah game (pertandingan) yang dimainkan dalam satu musim.",
}

def show_glossary(stats_list):
    with st.expander("Lihat Glosarium untuk Tab Ini"):
        unique_stats = sorted(list(set(stats_list)))
        for stat in unique_stats:
            if stat in GLOSSARY_DEFINITIONS:
                st.markdown(f"* {GLOSSARY_DEFINITIONS[stat]}")

if selected_tab == "LeBron: Journey & Legacy":
    st.title("LeBron James: Perjalanan Karier & Pencapaian 'GOAT'")
    st.markdown("Tugas uts ini akan mengambil studi kasus tentang salah satu pemain basket terhebat sepanjang masa Lebron Raymone james Sr..Visualisasi data ini bertujuan untuk mempermudah dalam meninjau pencapaian beliau selama ini dan kenapa beliau sering disebut sebagai “GOAT” dalam olahraga bola basket")
    
    show_glossary(['G', 'PTS', 'TRB', 'AST', 'WS', 'PER', 'TS%'])

    st.subheader("Career Overview (Regular Season)")
    total_seasons = len(df_lebron_season)
    total_teams = df_lebron_season['Team'].nunique()
    total_championships = int(df_lebron_season['Champion'].sum())
    age_range = f"{df_lebron_season['Age'].min()} - {df_lebron_season['Age'].max()}"

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Seasons", total_seasons)
    col2.metric("Teams Played", total_teams)
    col3.metric("Championships", total_championships)
    col4.metric("Age Range", age_range)

    st.markdown("### Career Totals (Regular Season)")
    total_games = int(df_lebron_season['G'].sum())
    
    estimated_total_pts = (df_lebron_season['PTS'] * df_lebron_season['G']).sum()
    estimated_total_trb = (df_lebron_season['TRB'] * df_lebron_season['G']).sum()
    estimated_total_ast = (df_lebron_season['AST'] * df_lebron_season['G']).sum()
        
    total_ws = df_lebron_season['WS'].sum()

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Games", f"{total_games:,}")
    col2.metric("Estimated Points", f"{estimated_total_pts:,.0f}")
    col3.metric("Estimated Rebounds", f"{estimated_total_trb:,.0f}")
    col4.metric("Win Shares Total", f"{total_ws:.1f}")

    st.markdown("### Career Averages (Per Game)")
    avg_ppg = estimated_total_pts / total_games
    avg_rpg = estimated_total_trb / total_games
    avg_apg = estimated_total_ast / total_games
    avg_ts = (df_lebron_season['TS%'] * df_lebron_season['FGA']).sum() / df_lebron_season['FGA'].sum()

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Avg PPG", f"{avg_ppg:.1f}")
    col2.metric("Avg RPG", f"{avg_rpg:.1f}")
    col3.metric("Avg APG", f"{avg_apg:.1f}")
    col4.metric("Avg TS%", f"{avg_ts:.1f}%") 

    st.markdown("### Career Highs (Single Season)")
    max_per = df_lebron_season['PER'].max()
    max_ws = df_lebron_season['WS'].max()
    max_ppg = df_lebron_season['PTS'].max()
    max_apg = df_lebron_season['AST'].max()

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Highest PER", f"{max_per:.1f}")
    per_idx = df_lebron_season['PER'].idxmax()
    col1.badge(f"Season: {df_lebron_season.loc[per_idx, 'Season']}")

    col2.metric("Highest WS", f"{max_ws:.1f}")
    ws_idx = df_lebron_season['WS'].idxmax()
    col2.badge(f"Season: {df_lebron_season.loc[ws_idx, 'Season']}")

    col3.metric("Highest PPG", f"{max_ppg:.1f}")
    pts_idx = df_lebron_season['PTS'].idxmax()
    col3.badge(f"Season: {df_lebron_season.loc[pts_idx, 'Season']}")

    col4.metric("Highest APG", f"{max_apg:.1f}")
    ast_idx = df_lebron_season['AST'].idxmax()
    col4.badge(f"Season: {df_lebron_season.loc[ast_idx, 'Season']}" )

    st.markdown("---")

    st.subheader("Career Timeline & Team Journey")
    df_sorted = df_lebron_season.sort_values('Year').reset_index(drop=True)

    df_sorted['ChampionNumber'] = 0
    champ_counter = 0
    for i, row in df_sorted.iterrows():
        if row.get('Champion', 0) == 1:
            champ_counter += 1
            df_sorted.at[i, 'ChampionNumber'] = champ_counter

    fig_timeline = go.Figure()
    
    # 4. Gunakan palet warna baru yang cerah
    team_styles = {
        'CLE': {'color': TEAM_COLORS_DARK['CLE'], 'symbol': 'circle'},
        'MIA': {'color': TEAM_COLORS_DARK['MIA'], 'symbol': 'square'},
        'LAL': {'color': TEAM_COLORS_DARK['LAL'], 'symbol': 'diamond'}
    }

    teams_in_data = df_sorted["Team"].dropna().unique()
    y_map = {team: i for i, team in enumerate(teams_in_data)}

    for team, y in y_map.items():
        team_data = df_sorted[df_sorted["Team"] == team].dropna(subset=['PTS', 'Team'])
        team_data = team_data.sort_values('Year').reset_index(drop=True)
        # Gunakan warna abu-abu jika tim tidak ada di palet
        style = team_styles.get(team, {'color': 'gray', 'symbol': 'circle'})

        segments = []
        current_segment = [team_data.iloc[0]]
        for i in range(1, len(team_data)):
            if team_data.iloc[i]['Year'] - team_data.iloc[i-1]['Year'] > 1:
                segments.append(pd.DataFrame(current_segment))
                current_segment = []
            current_segment.append(team_data.iloc[i])
        if current_segment:
            segments.append(pd.DataFrame(current_segment))

        for seg in segments:
            hover_text = [
                f"<b>{team}</b><br>Season: {r.get('Season', '')}<br>Age: {r.get('Age', '')}<br>PPG: {r.get('PTS', 0):.1f}" +
                (f"<br><b>Champion #{int(r.get('ChampionNumber',0))}</b>" if r.get('Champion', 0) == 1 else "")
                for _, r in seg.iterrows()
            ]
            # 'yellow' sudah bagus di tema gelap
            marker_color = ['yellow' if r.get('Champion', 0) == 1 else style['color'] for _, r in seg.iterrows()]
            fig_timeline.add_trace(go.Scatter(
                x=seg['Year'],
                y=[y]*len(seg),
                mode='markers+lines',
                name=team,
                line=dict(color=style['color'], width=6),
                marker=dict(size=12, color=marker_color, symbol=style['symbol'], line=dict(color='white', width=1)),
                text=hover_text,
                hoverinfo='text',
                showlegend=True
            ))

    fig_timeline.update_layout(
        height=350,
        showlegend=False,
        yaxis=dict(
            tickvals=list(y_map.values()),
            ticktext=list(y_map.keys()),
            title="Team",
            showgrid=False,
            zeroline=False
        ),
        xaxis=dict(
            title="Year",
            showgrid=True,
            dtick=1
        ),
        title="LeBron's Team Journey Through The Years (Seasons with Rings marked Yellow)",
        hovermode="x unified"
        # 5. Tidak perlu manual setel 'plot_bgcolor', dll.
    )
    st.plotly_chart(fig_timeline, use_container_width=True)

elif selected_tab == "LeBron: Peak Performance":
    st.title("🎯 Kapan Puncak Performa LeBron?")
    st.markdown("""
    Tab ini menganalisis musim-musim puncak LeBron (PER, WS, VORP) dan efektivitasnya di berbagai tim (Cavaliers, Heat, Lakers) 
    untuk menjawab pertanyaan: *'Pada tahun berapa beliau mencapai puncak performa & di tim mana ia paling efektif?'*
    """)

    show_glossary(['PER', 'WS', 'VORP', 'PTS', 'AST', 'TRB', 'USG%', 'TS%'])

    if df_lebron_season.empty:
        st.warning("Data LeBron James tidak ditemukan.")
    else:

        st.markdown("## 📊 Analisis Musim Puncak")

        col1, col2 = st.columns([2, 1])

        with col1:
            st.subheader("🏆 Musim Terbaik Berdasarkan Metrik")
            available_metrics = {
                'PER': 'Player Efficiency Rating',
                'WS': 'Win Shares',
                'VORP': 'Value Over Replacement Player',
                'PTS': 'Points Per Game',
                'AST': 'Assists Per Game',
                'TRB': 'Rebounds Per Game'
            }
            
            valid_metrics = {k: v for k, v in available_metrics.items() if k in df_lebron_season.columns}

            if not valid_metrics:
                 st.warning("Kolom metrik (PER, WS, dll.) tidak ditemukan.")
            else:
                peak_metric = st.selectbox(
                    "Pilih Metrik Penilaian:",
                    options=list(valid_metrics.keys()),
                    format_func=lambda x: f"{x} - {valid_metrics[x]}",
                    index=0
                )

                df_filtered = df_lebron_season.dropna(subset=[peak_metric])
                if peak_metric in ['PER', 'WS', 'VORP', 'PTS'] and (df_filtered[peak_metric] == 0).any():
                    df_filtered = df_filtered[df_filtered[peak_metric] > 0]
                
                n_top = min(5, len(df_filtered))
                df_top = df_filtered.nlargest(n_top, peak_metric)[['Season', 'Team', 'Age', peak_metric, 'MP', 'G']].round(2)

                df_top['Rank'] = range(1, n_top + 1)
                df_top = df_top[['Rank', 'Season', 'Team', 'Age', peak_metric, 'MP', 'G']]

                fig_peak = px.bar(
                    df_top.sort_values(peak_metric, ascending=True), 
                    x=peak_metric,
                    y='Season',
                    color='Team',
                    orientation='h',
                    title=f"Top Musim LeBron Berdasarkan {peak_metric}",
                    hover_name='Season',
                    hover_data={'Season':False, 
                                'Age': True,
                                'Team': True,
                                'MP': ':.1f',
                                'G': True,
                                peak_metric: ':.1f'}, 
                    color_discrete_map=TEAM_COLORS_DARK # 6. Gunakan palet warna baru
                )

                fig_peak.update_layout(
                    yaxis_title="Musim",
                    xaxis_title=peak_metric,
                    height=400,
                    showlegend=True,
                    legend_title_text='Tim'
                    # 7. Hapus 'plot_bgcolor', 'paper_bgcolor', 'font_color', 'gridcolor'
                    # Template 'plotly_dark' sudah mengaturnya.
                )
                st.plotly_chart(fig_peak, use_container_width=True)


        with col2:
            st.subheader("📈 Statistik Puncak")
            # Pastikan df_top ada sebelum mengakses
            if 'df_top' in locals() and not df_top.empty:
                best_season = df_top.iloc[0] # Ambil musim terbaik (rank 1)
                # Gunakan safe_mean untuk rata-rata
                career_avg = safe_mean(df_lebron_season.get(peak_metric))
                difference = best_season[peak_metric] - career_avg

                metric_col1, metric_col2 = st.columns(2)

                with metric_col1:
                    st.metric(
                        label=f"Musim Terbaik ({best_season['Season']})",
                        value=f"{best_season[peak_metric]:.1f}",
                        help=f"Team: {best_season['Team']} | Age: {best_season['Age']}"
                    )

                with metric_col2:
                    if difference != 0: # Hanya tampilkan delta jika ada perbedaan
                         delta_text = f"{difference:+.1f}" # Format + atau -
                         delta_color = "normal" if difference > 0 else "inverse"
                         st.metric(
                             label="vs Rata-rata Karier",
                             value=f"{career_avg:.1f}",
                             delta=delta_text,
                             delta_color=delta_color
                         )
                    else:
                         st.metric(label="Rata-rata Karier", value=f"{career_avg:.1f}")


                # Team performance comparison
                st.subheader("**Performa Rata-rata per Tim:**")
                team_avg = df_lebron_season.groupby('Team')[peak_metric].mean().round(2)
                 # Map singkatan ke nama tim lengkap
                team_name_map = {'CLE': 'Cavaliers', 'MIA': 'Heat', 'LAL': 'Lakers'}
                for team_abbr, avg in team_avg.items():
                    team_full_name = team_name_map.get(team_abbr, team_abbr) # Gunakan nama lengkap jika ada
                    st.write(f"• **{team_full_name}**: {avg:.1f}")

                # Age analysis
                st.subheader("**Usia Rata-rata Terbaik:**")
                if peak_metric in df_lebron_season.columns:
                     # Filter NaN sebelum groupby dan idxmax
                     age_perf = df_lebron_season.dropna(subset=[peak_metric]).groupby('Age')[peak_metric].mean()
                     if not age_perf.empty:
                          best_age = age_perf.idxmax()
                          st.write(f"Usia dengan rata-rata {peak_metric} tertinggi: **{best_age} tahun**")
                     else:
                          st.write("Tidak cukup data usia.")
                else:
                    st.write("Metrik tidak valid untuk analisis usia.")
            else:
                st.info("Pilih metrik untuk melihat statistik puncak.")


        # Section 2: Efficiency Analysis
        st.markdown("---")
        st.header("Analisis Efisiensi")
        st.markdown("""
        Grafik di bawah memetakan **Efisiensi Tembakan (TS%)** LeBron terhadap **Tingkat Penggunaannya (USG%)** di setiap musim.
        - **TS% (Sumbu Y):** Mengukur seberapa efisien seorang pemain mencetak poin, memperhitungkan tembakan 2 angka, 3 angka, dan free throw. Semakin tinggi, semakin baik.
        - **USG% (Sumbu X):** Mengukur seberapa besar peran ofensif pemain dalam tim (persentase *possession* yang diakhiri oleh pemain).
        - **Ukuran Titik:** Merepresentasikan kontribusi total (Win Shares atau Poin).
        - **Garis Referensi:** Menunjukkan rata-rata karier LeBron untuk kedua metrik.

        **Interpretasi Kuadran:**
        * **Kanan Atas (Hijau):** Penggunaan Tinggi & Efisiensi Tinggi (Ideal untuk bintang utama) - *Beban berat, hasil maksimal.*
        * **Kiri Atas (Biru Muda):** Penggunaan Rendah & Efisiensi Tinggi (Ideal untuk pemain peran efisien) - *Tidak terlalu dominan, tapi efektif.*
        * **Kanan Bawah (Oranye):** Penggunaan Tinggi & Efisiensi Rendah (Kurang ideal) - *Banyak mencoba, hasil kurang.*
        * **Kiri Bawah (Merah):** Penggunaan Rendah & Efisiensi Rendah (Paling tidak ideal).
        """)

        df_eff = df_lebron_season.dropna(subset=['USG%', 'TS%']) # Filter NaN sebelum plot

        if not df_eff.empty:
            fig_eff = px.scatter(
                df_eff,
                x='USG%',
                y='TS%',
                color='Team',

                size='PTS' if 'WS' not in df_eff.columns or df_eff['WS'].sum() == 0 else 'WS',
                hover_name='Season', 
                hover_data={
                    'Season': False, 
                    'Age': True,
                    'Team': True,
                    'PTS': ':.1f',
                    'AST': ':.1f',
                    'TRB': ':.1f',
                    'USG%': ':.1f', 
                    'TS%': ':.1f'   
                },
                title="📊 Efisiensi (TS%) vs. Penggunaan (USG%) Sepanjang Karier",
                size_max=20, # Ukuran maksimal titik
                color_discrete_map=TEAM_COLORS_DARK # 8. Gunakan palet warna baru
            )

            avg_usage = df_eff['USG%'].mean()
            avg_ts = df_eff['TS%'].mean()
            
            # Warna #FFD700 (gold) sudah bagus di tema gelap
            fig_eff.add_vline(
                x=avg_usage, line_dash="dash", line_color="#FFD700",
                annotation_text=f"Avg USG%: {avg_usage:.1f}%", annotation_font_color="#FFD700"
            )
            fig_eff.add_hline(
                y=avg_ts, line_dash="dash", line_color="#FFD700", 
                annotation_text=f"Avg TS%: {avg_ts:.1f}%", annotation_font_color="#FFD700"
            )

            fig_eff.update_layout(
                xaxis_title="Usage Percentage (USG%) →",
                yaxis_title="True Shooting Percentage (TS%) →",
                height=500,
                legend_title_text='Tim'
                # 9. Hapus 'plot_bgcolor', 'paper_bgcolor', 'font_color', 'gridcolor'
            )
            st.plotly_chart(fig_eff, use_container_width=True)
        else:
            st.warning("Tidak cukup data (USG% dan TS%) untuk menampilkan grafik efisiensi.")


        st.markdown("---")  
        st.header("Insights")

        col1, col2, col3 = st.columns(3)

        with col1:
            if 'Age' in df_lebron_season.columns and 'PER' in df_lebron_season.columns and 'WS' in df_lebron_season.columns:
                peak_age_stats = df_lebron_season.dropna(subset=['PER', 'WS', 'PTS']).groupby('Age').agg({
                    'PER': 'mean',
                    'WS': 'mean',
                    'PTS': 'mean'
                }).round(2)
                if not peak_age_stats.empty:
                    # Gunakan safe_idxmax untuk keamanan
                    best_age_per_idx = safe_idxmax(peak_age_stats.get('PER'))
                    best_age_ws_idx = safe_idxmax(peak_age_stats.get('WS'))

                    if best_age_per_idx is not None:
                        st.metric("Usia Puncak (Avg PER)", f"{best_age_per_idx} tahun")
                    else:
                        st.metric("Usia Puncak (Avg PER)", "N/A")

                    if best_age_ws_idx is not None:
                        st.metric("Usia Puncak (Avg WS)", f"{best_age_ws_idx} tahun")
                    else:
                        st.metric("Usia Puncak (Avg WS)", "N/A")
                else:
                    st.metric("Usia Puncak (Avg PER)", "N/A")
                    st.metric("Usia Puncak (Avg WS)", "N/A")
            else:
                 st.metric("Usia Puncak (Avg PER)", "N/A")
                 st.metric("Usia Puncak (Avg WS)", "N/A")


        with col2:

            team_name_map = {'CLE': 'Cavaliers', 'MIA': 'Heat', 'LAL': 'Lakers'}
            if 'Team' in df_lebron_season.columns and 'PER' in df_lebron_season.columns and 'WS' in df_lebron_season.columns:
                team_perf = df_lebron_season.dropna(subset=['PER', 'WS']).groupby('Team').agg({
                    'PER': 'mean',
                    'WS': 'mean'
                })
                if not team_perf.empty:
                    best_team_per_idx = safe_idxmax(team_perf.get('PER'))
                    best_team_ws_idx = safe_idxmax(team_perf.get('WS'))

                    if best_team_per_idx is not None:
                        st.metric("Tim Terbaik (Avg PER)", team_name_map.get(best_team_per_idx, best_team_per_idx))
                    else:
                        st.metric("Tim Terbaik (Avg PER)", "N/A")

                    if best_team_ws_idx is not None:
                         st.metric("Tim Terbaik (Avg WS)", team_name_map.get(best_team_ws_idx, best_team_ws_idx))
                    else:
                         st.metric("Tim Terbaik (Avg WS)", "N/A")
                else:
                    st.metric("Tim Terbaik (Avg PER)", "N/A")
                    st.metric("Tim Terbaik (Avg WS)", "N/A")
            else:
                st.metric("Tim Terbaik (Avg PER)", "N/A")
                st.metric("Tim Terbaik (Avg WS)", "N/A")


        with col3:
            st.subheader("📈 Standart Deviation")

            if 'PER' in df_lebron_season.columns and 'WS' in df_lebron_season.columns:
                per_std = df_lebron_season['PER'].std()
                ws_std = df_lebron_season['WS'].std()

                def interpret_std(std_value):
                    if std_value < 2:
                        return "🟢 Sangat Konsisten"
                    elif std_value < 4:
                        return "🟡 Cukup Konsisten"
                    elif std_value < 6:
                        return "🟠 Fluktuatif"
                    else:
                        return "🔴 Tidak Konsisten"

                st.metric("Konsistensi PER", f"{per_std:.2f}", interpret_std(per_std))
                st.metric("Konsistensi WS", f"{ws_std:.2f}", interpret_std(ws_std))

                st.caption("""
                **Catatan:** • Std Dev (Standard Deviation) mengukur seberapa besar fluktuasi performa tahunan.  
                • Nilai **rendah → performa stabil**, nilai **tinggi → performa naik-turun**.  
                """)
            else:
                st.metric("Konsistensi PER (Std Dev)", "N/A")
                st.metric("Konsistensi WS (Std Dev)", "N/A")

    
#Tab Legends Compared
elif selected_tab == "Legends Compared (MJ vs LBJ)":
    st.title("🏀 Analisis GOAT: LeBron James vs. Michael Jordan")
    st.markdown("""
    Tab ini membandingkan statistik karier (musim reguler dan playoff) antara LeBron James dan Michael Jordan 
    berdasarkan usia untuk menjawab pertanyaan: *'MJ vs LeBron, siapa yang lebih unggul secara statistik?'*
    """)
    
    show_glossary(['PTS', 'AST', 'TRB', 'WS', 'PER', 'VORP', 'TS%'])

    df_legends_season = df_season[df_season['Player'].isin(['LeBron James', 'Michael Jordan'])].copy()
    df_legends_playoffs = df_playoffs[df_playoffs['Player'].isin(['LeBron James', 'Michael Jordan'])].copy()

    # Career Overview Section
        # Career Overview Section
    st.markdown("## 📊 Ringkasan Karier")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Michael Jordan Career Stats
        mj_season = df_legends_season[df_legends_season['Player'] == 'Michael Jordan']
        mj_playoffs = df_legends_playoffs[df_legends_playoffs['Player'] == 'Michael Jordan']
        
        # Display MJ image
        st.image("https.cdn.nba.com/headshots/nba/latest/1040x760/893.png", width=150)
        
        st.subheader("👑 Michael Jordan")
        
        # Basic stats
        mj_seasons = len(mj_season)
        mj_championships = 6
        mj_mvp = 5
        mj_fmvp = 6
        mj_teams = mj_season['Team'].nunique()
        mj_age_range = f"{mj_season['Age'].min()}-{mj_season['Age'].max()}"
        
        # Calculate career totals
        mj_total_games = mj_season['G'].sum()
        mj_total_pts = (mj_season['PTS'] * mj_season['G']).sum()
        mj_total_reb = (mj_season['TRB'] * mj_season['G']).sum()
        mj_total_ast = (mj_season['AST'] * mj_season['G']).sum()
        
        col1a, col1b = st.columns(2)
        with col1a:
            st.metric("Total Musim", mj_seasons)
            st.metric("MVP", mj_mvp)
            st.metric("Tim", mj_teams)
            st.metric("Total Game", f"{mj_total_games:,}")
        with col1b:
            st.metric("Gelar Juara", mj_championships)
            st.metric("Finals MVP", mj_fmvp)
            st.metric("Rentang Usia", mj_age_range)
            st.metric("Total Poin", f"{mj_total_pts:,.0f}")
        
    with col2:
        # LeBron James Career Stats
        lbj_season = df_legends_season[df_legends_season['Player'] == 'LeBron James']
        lbj_playoffs = df_legends_playoffs[df_legends_playoffs['Player'] == 'LeBron James']
        
        # Display LeBron image
        st.image("https.cdn.nba.com/headshots/nba/latest/1040x760/2544.png", width=150)
        
        st.subheader("🤴 LeBron James")
        
        # Basic stats
        lbj_seasons = len(lbj_season)
        lbj_championships = 4
        lbj_mvp = 4
        lbj_fmvp = 4
        lbj_teams = lbj_season['Team'].nunique()
        lbj_age_range = f"{lbj_season['Age'].min()}-{lbj_season['Age'].max()}"
        
        # Calculate career totals
        lbj_total_games = lbj_season['G'].sum()
        lbj_total_pts = (lbj_season['PTS'] * lbj_season['G']).sum()
        lbj_total_reb = (lbj_season['TRB'] * lbj_season['G']).sum()
        lbj_total_ast = (lbj_season['AST'] * lbj_season['G']).sum()
        
        col2a, col2b = st.columns(2)
        with col2a:
            st.metric("Total Musim", lbj_seasons)
            st.metric("MVP", lbj_mvp)
            st.metric("Tim", lbj_teams)
            st.metric("Total Game", f"{lbj_total_games:,}")
        with col2b:
            st.metric("Gelar Juara", lbj_championships)
            st.metric("Finals MVP", lbj_fmvp)
            st.metric("Rentang Usia", lbj_age_range)
            st.metric("Total Poin", f"{lbj_total_pts:,.0f}")

    # Per Game Comparison Section
    st.markdown("## 📈 Perbandingan Rata-rata (Per Game)")
    
    # Calculate averages
    mj_pts_avg = mj_season['PTS'].mean()
    mj_ast_avg = mj_season['AST'].mean()
    mj_trb_avg = mj_season['TRB'].mean()
    mj_ts_avg = mj_season['TS%'].mean() if 'TS%' in mj_season.columns else 0
    mj_per_avg = mj_season['PER'].mean() if 'PER' in mj_season.columns else 0

    lbj_pts_avg = lbj_season['PTS'].mean()
    lbj_ast_avg = lbj_season['AST'].mean()
    lbj_trb_avg = lbj_season['TRB'].mean()
    lbj_ts_avg = lbj_season['TS%'].mean() if 'TS%' in lbj_season.columns else 0
    lbj_per_avg = lbj_season['PER'].mean() if 'PER' in lbj_season.columns else 0

    # Regular Season Stats
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("🏀 Musim Reguler")
        
        # Michael Jordan - Regular Season
        st.markdown("**Michael Jordan**")
        c1, c2, c3, c4, c5 = st.columns(5)
        with c1:
            st.metric("PPG", f"{mj_pts_avg:.1f}")
        with c2:
            st.metric("APG", f"{mj_ast_avg:.1f}")
        with c3:
            st.metric("RPG", f"{mj_trb_avg:.1f}")
        with c4:
            st.metric("TS%", f"{mj_ts_avg:.1f}%")
        with c5:
            st.metric("PER", f"{mj_per_avg:.1f}")
    
    with col2:
        st.subheader("🏀 Musim Reguler")
        
        # LeBron James - Regular Season
        st.markdown("**LeBron James**")
        c1, c2, c3, c4, c5 = st.columns(5)
        with c1:
            st.metric("PPG", f"{lbj_pts_avg:.1f}")
        with c2:
            st.metric("APG", f"{lbj_ast_avg:.1f}")
        with c3:
            st.metric("RPG", f"{lbj_trb_avg:.1f}")
        with c4:
            st.metric("TS%", f"{lbj_ts_avg:.1f}%")
        with c5:
            st.metric("PER", f"{lbj_per_avg:.1f}")

    # Playoff Comparison
    if not df_legends_playoffs.empty:
        st.markdown("## 🏆 Performa Playoff")
        
        mj_playoff_pts = mj_playoffs['PTS'].mean()
        mj_playoff_ast = mj_playoffs['AST'].mean()
        mj_playoff_trb = mj_playoffs['TRB'].mean()

        lbj_playoff_pts = lbj_playoffs['PTS'].mean()
        lbj_playoff_ast = lbj_playoffs['AST'].mean()
        lbj_playoff_trb = lbj_playoffs['TRB'].mean()

        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("**Michael Jordan**")
            c1, c2, c3 = st.columns(3)
            with c1:
                playoff_improvement_pts = mj_playoff_pts - mj_pts_avg
                st.metric("PPG", f"{mj_playoff_pts:.1f}", 
                            delta=f"{playoff_improvement_pts:+.1f}",
                            delta_color="normal" if playoff_improvement_pts > 0 else "inverse")
            with c2:
                playoff_improvement_ast = mj_playoff_ast - mj_ast_avg
                st.metric("APG", f"{mj_playoff_ast:.1f}", 
                            delta=f"{playoff_improvement_ast:+.1f}",
                            delta_color="normal" if playoff_improvement_ast > 0 else "inverse")
            with c3:
                playoff_improvement_trb = mj_playoff_trb - mj_trb_avg
                st.metric("RPG", f"{mj_playoff_trb:.1f}", 
                            delta=f"{playoff_improvement_trb:+.1f}",
                            delta_color="normal" if playoff_improvement_trb > 0 else "inverse")
        
        with col2:
            st.markdown("**LeBron James**")
            c1, c2, c3 = st.columns(3)
            with c1:
                playoff_improvement_pts_lbj = lbj_playoff_pts - lbj_pts_avg
                st.metric("PPG", f"{lbj_playoff_pts:.1f}", 
                            delta=f"{playoff_improvement_pts_lbj:+.1f}",
                            delta_color="normal" if playoff_improvement_pts_lbj > 0 else "inverse")
            with c2:
                playoff_improvement_ast_lbj = lbj_playoff_ast - lbj_ast_avg
                st.metric("APG", f"{lbj_playoff_ast:.1f}", 
                            delta=f"{playoff_improvement_ast_lbj:+.1f}",
                            delta_color="normal" if playoff_improvement_ast_lbj > 0 else "inverse")
            with c3:
                playoff_improvement_trb_lbj = lbj_playoff_trb - lbj_trb_avg
                st.metric("RPG", f"{lbj_playoff_trb:.1f}", 
                            delta=f"{playoff_improvement_trb_lbj:+.1f}",
                            delta_color="normal" if playoff_improvement_trb_lbj > 0 else "inverse")

    # Career Progression Charts
    st.markdown("## 📊 Perkembangan Karier Berdasarkan Usia")
    
    tab1, tab2 = st.tabs(["🏀 Musim Reguler", "🏆 Playoff"])
    
    with tab1:
        st.subheader("Perbandingan Statistik Musim Reguler")
        
        col1, col2 = st.columns([3, 1])
        
        with col1:
            available_stats_season = ['PTS', 'AST', 'TRB', 'WS', 'PER', 'VORP', 'TS%']
            stat_to_compare = st.selectbox(
                "Pilih Statistik:", 
                options=available_stats_season, 
                index=0,
                key="season_stat"
            )
            
            df_compare = df_legends_season[df_legends_season[stat_to_compare].notna()]
            
            if not df_compare.empty:
                fig_compare = px.line(
                    df_compare, 
                    x='Age', 
                    y=stat_to_compare, 
                    color='Player',
                    title=f"Perkembangan {stat_to_compare} berdasarkan Usia - Musim Reguler",
                    markers=True,
                    color_discrete_map=LEGEND_COLORS_DARK # 10. Gunakan palet warna legenda
                )
                
                fig_compare.update_layout(
                    height=500,
                    xaxis_title="Usia",
                    yaxis_title=stat_to_compare,
                    legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
                )
                
                st.plotly_chart(fig_compare, use_container_width=True)
        
        with col2:
            st.markdown("**📈 Insight:**")
            if stat_to_compare == 'PTS':
                st.info("""
                **Scoring Pattern:**
                - MJ: Peak scoring di usia 25-32
                - LeBron: Konsisten tinggi sepanjang karier
                """)
            elif stat_to_compare == 'AST':
                st.info("""
                **Playmaking:**
                - LeBron: Assist lebih tinggi, role sebagai playmaker
                - MJ: Scoring guard dengan assist solid
                """)
            elif stat_to_compare == 'PER':
                st.info("""
                **Efficiency:**
                - Keduanya memiliki PER sangat tinggi
                - Peak efficiency di usia prime
                """)
    
    with tab2:
        if not df_legends_playoffs.empty:
            st.subheader("Perbandingan Statistik Playoff")
            
            col1, col2 = st.columns([3, 1])
            
            with col1:
                available_stats_playoffs = ['PTS', 'AST', 'TRB']
                stat_to_compare_playoffs = st.selectbox(
                    "Pilih Statistik:", 
                    options=available_stats_playoffs, 
                    index=0,
                    key="playoff_stat"
                )
                
                df_compare_playoffs = df_legends_playoffs[df_legends_playoffs[stat_to_compare_playoffs].notna()]
                
                if not df_compare_playoffs.empty:
                    fig_compare_playoffs = px.line(
                        df_compare_playoffs, 
                        x='Age', 
                        y=stat_to_compare_playoffs, 
                        color='Player',
                        title=f"Perkembangan {stat_to_compare_playoffs} berdasarkan Usia - Playoff",
                        markers=True,
                        color_discrete_map=LEGEND_COLORS_DARK # 11. Gunakan palet warna legenda
                    )
                    
                    fig_compare_playoffs.update_layout(
                        height=500,
                        xaxis_title="Usia",
                        yaxis_title=stat_to_compare_playoffs,
                        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
                    )
                    
                    st.plotly_chart(fig_compare_playoffs, use_container_width=True)
            
            with col2:
                st.markdown("**🎯 Playoff Performance:**")
                st.success("""
                **Clutch Factor:**
                - MJ: Legendary di playoff
                - LeBron: Konsistensi luar biasa
                - Keduanya elevate game di postseason
                """)

    # Final Comparison Summary
    st.markdown("---")
    st.markdown("## 🏅 Ringkasan Perbandingan")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric(
            "Rata-rata PPG Karier",
            f"MJ: {mj_pts_avg:.1f} | LBJ: {lbj_pts_avg:.1f}",
            delta=f"{lbj_pts_avg - mj_pts_avg:+.1f}",
            delta_color="normal" if lbj_pts_avg < mj_pts_avg else "inverse"
        )
    
    with col2:
        st.metric(
            "Rata-rata APG Karier", 
            f"MJ: {mj_ast_avg:.1f} | LBJ: {lbj_ast_avg:.1f}",
            delta=f"{lbj_ast_avg - mj_ast_avg:+.1f}",
            delta_color="normal" if lbj_ast_avg > mj_ast_avg else "inverse"
        )
    
    with col3:
        st.metric(
            "Rata-rata RPG Karier",
            f"MJ: {mj_trb_avg:.1f} | LBJ: {lbj_trb_avg:.1f}", 
            delta=f"{lbj_trb_avg - mj_trb_avg:+.1f}",
            delta_color="normal" if lbj_trb_avg > mj_trb_avg else "inverse"
        )

#Tab Longevity
elif selected_tab == "Endurance & Longevity":
    st.title("🕰️ Tanda-Tanda Penurunan Performa? (Longevity)")
    st.markdown("Tab ini membandingkan kurva karier LeBron dengan legenda lain (seperti Carter, Nowitzki, Parish) berdasarkan usia untuk menjawab pertanyaan: *'Apakah LeBron menunjukkan tanda-tanda penurunan performa?'*")
    
    show_glossary(['G', 'PTS', 'WS', 'PER', 'MP'])

    default_players = ['LeBron James', 'Vince Carter', 'Dirk Nowitzki', 'Kevin Garnett', 'Robert Parish', 'Michael Jordan']
    available_players = list(df_season['Player'].dropna().unique())
    selected_players = st.multiselect("Pilih Pemain untuk Dibandingkan:", options=available_players, default=[p for p in default_players if p in available_players])
    
    df_longevity = df_season[df_season['Player'].isin(selected_players)].copy()
    
    col1, col2 = st.columns([1, 2])
    with col1:
        st.subheader("📊 Total Kumulatif")
        cumulative_stat = st.radio("Pilih Statistik Kumulatif:", ('Total Games', 'Total Points', 'Total Win Shares'))
        
        df_cumulative = pd.DataFrame()
        if cumulative_stat == 'Total Games':
            df_cumulative = df_longevity.groupby('Player')['G'].sum().reset_index().rename(columns={'G': 'Total'})
            df_cumulative['Total'] = df_cumulative['Total'].fillna(0).astype(int)
        
        elif cumulative_stat == 'Total Points':
            df_longevity['Total_PTS'] = df_longevity['PTS'] * df_longevity['G']
            df_cumulative = df_longevity.groupby('Player')['Total_PTS'].sum().reset_index().rename(columns={'Total_PTS': 'Total'})
            df_cumulative['Total'] = df_cumulative['Total'].fillna(0).astype(int)
        
        else:
            df_cumulative = df_longevity.groupby('Player')['WS'].sum().reset_index().rename(columns={'WS': 'Total'})
            df_cumulative['Total'] = df_cumulative['Total'].fillna(0)

        # 12. Chart ini akan otomatis menggunakan template 'plotly_dark'
        fig_cumulative = px.bar(df_cumulative.sort_values('Total', ascending=False), x='Player', y='Total', color='Player', title=f"{cumulative_stat} Sepanjang Karier")
        fig_cumulative.update_layout(xaxis_title=None, showlegend=False)
        st.plotly_chart(fig_cumulative, use_container_width=True)
        
        # Insight untuk cumulative stats
        st.markdown("**💡 Insight Kumulatif:**")
        if cumulative_stat == 'Total Games':
            st.info("""
            **Durability & Longevity:**
            - Robert Parish: 1,611 games (terbanyak sepanjang masa)
            - Vince Carter: 1,541 games (longevity luar biasa)
            - LeBron: Masih aktif, terus bertambah
            """)
        elif cumulative_stat == 'Total Points':
            st.info("""
            **Scoring Legacy:**
            - LeBron: All-time leading scorer NBA
            - Dirk: Scoring tertinggi untuk power forward
            - MJ: Efficiency scoring yang legendaris
            """)
        else:
            st.info("""
            **Win Shares (Kontribusi Kemenangan):**
            - LeBron & MJ: Win Shares sangat tinggi
            - Menunjukkan impact besar untuk tim
            - Konsistensi sepanjang karier
            """)

    with col2:
        st.subheader("📈 Statistik Berdasarkan Usia")
        longevity_stat_options = ['PTS', 'PER', 'WS', 'MP', 'G']
        longevity_stat = st.selectbox("Pilih Statistik (vs. Usia):", options=longevity_stat_options, index=0)
        df_longevity_filtered = df_longevity[df_longevity[longevity_stat].notna()]
        
        # 13. Chart ini juga akan otomatis menggunakan template 'plotly_dark'
        # Plotly akan memberikan warna cerah yang berbeda untuk setiap pemain
        fig_longevity = px.line(df_longevity_filtered, x='Age', y=longevity_stat, color='Player', title=f"{longevity_stat} Berdasarkan Usia", markers=True)
        fig_longevity.update_layout(xaxis=dict(dtick=1))
        st.plotly_chart(fig_longevity, use_container_width=True)
        
        # Insight untuk trend berdasarkan usia
        st.markdown("**🔍 Analisis Trend Berdasarkan Usia:**")
        
        if longevity_stat == 'PTS':
            st.success("""
            **Scoring Pattern:**
            - **LeBron**: Konsisten tinggi, penurunan gradual di usia 35+
            - **MJ**: Peak di usia 28-32, pensiun di 35
            - **Vince Carter**: Transformasi dari scorer ke role player
            - **Dirk**: Maintain scoring sampai usia 38
            """)
            
        elif longevity_stat == 'PER':
            st.success("""
            **Efficiency Trend:**
            - **LeBron**: PER >25 untuk 15+ musim (belum ada precedent)
            - **MJ**: Peak efficiency sangat tinggi, pensiun di puncak
            - **KG & Dirk**: Maintain solid efficiency sampai usia 36-37
            - **Robert Parish**: Efficiency stabil sebagai role player
            """)
            
        elif longevity_stat == 'WS':
            st.success("""
            **Win Shares Progression:**
            - **LeBron**: WS tinggi konsisten, adaptasi role
            - **MJ**: Peak WS extraordinary, pensiun masih produktif
            - **Veteran lain**: Penurunan lebih tajam di usia 35+
            - LeBron menunjukkan longevity win production terbaik
            """)
            
        elif longevity_stat == 'MP':
            st.success("""
            **Minutes Management:**
            - **LeBron**: Minutes dikelola smarter di usia 30+
            - **Young stars**: 38+ minutes di prime
            - **Veteran**: Minutes turun drastis di usia 35+
            - Modern load management vs old school durability
            """)
            
        else:  # G (Games)
            st.success("""
            **Games Played Pattern:**
            - **LeBron**: Konsisten 60+ games sampai usia 38
            - **Ironmen**: 80+ games di era sebelumnya
            - **Modern era**: Load management mengurangi total games
            - Durability vs injury prevention trade-off
            """)
            
    st.markdown("### 💎 Kesimpulan Longevity LeBron")
    st.info("""
    **LeBron James menunjukkan pola longevity yang UNIK dalam sejarah NBA:**
    
    ✅ **Konsistensi Luar Biasa**: Maintain elite production di usia 38+
    ✅ **Adaptasi Brilliant**: Transformasi dari athletic force ke cerebral maestro  
    ✅ **Durability + Load Management**: Kombinasi modern yang optimal
    ✅ **Skill Evolution**: Shooting & playmaking meningkat seiring usia
    
    **Dibanding legenda lain, LeBron tidak menunjukkan penurunan tajam yang typical, 
    melainkan gradual decline dengan maintained high-level impact.**
    """)

st.markdown("---")
st.caption(f"Data source: www.basketball-reference.com")