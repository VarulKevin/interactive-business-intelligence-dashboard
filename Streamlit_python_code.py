#Importing the required libraries
import streamlit as st
import pandas as pd
import plotly.express as px 
import time

# Setting the page titel and layout
st.set_page_config(layout="wide", page_title="NBA Dashboard", page_icon="https://assets.change.org/photos/1/ga/gh/ORgAghaqrCpZIAy-1600x900-noPad.jpg?1580402388")


# Load the data
@st.cache_data
def load_data():
    return pd.read_csv("dashboard_data.csv")

df= load_data()

# Sidebar Information
st.sidebar.markdown("## 🧾 About This Dashboard")
st.sidebar.info("""
This dashbaord is an interactive platform about American Basketball League(NBA) where users can:
- Analyze indivual player stats across multiple seasons
- Team performance overview
- Some extra analysed information that the users can choose to view
- Team Offensive and Defensive stats
- Comparing Offensive and Defensive stats according to positions
- Key metrics and Insghts as well as the datasets used.   

Data spans from **1991 to 2021**.
""")

# Player Position Info
st.sidebar.markdown("## 🧩 Player Positions (Full Forms)")
st.sidebar.markdown("""
- **PG** — Point Guard  
- **SG** — Shooting Guard  
- **SF** — Small Forward  
- **PF** — Power Forward  
- **C** — Center  
""")


# Set the page title
st.markdown("<h1 style='text-align: center;'>🏀 NBA Player Statistics Dashboard</h1>", unsafe_allow_html=True)


# --- Connected Visualizations ---
st.header("📊 Player Statistics Overview - Connected Visualization")
selected_player = st.selectbox("Select a Player:", df['Player'].unique())

# Filter to select player
player_stats = df[df['Player'] == selected_player]

# Selecting player position
selected_position = st.selectbox("Select Position:", player_stats['Position'].unique())

# FIlter player stats according to position
position_player_stats = player_stats[player_stats['Position'] == selected_position]

# Display player information for the selected position
st.subheader(f"Player Stats at Position {selected_position}")
st.write(position_player_stats[['PointsPerGame', 'TotalReboundPerGame', 'AssistsPerGame','Year']])

# Displaying the interactive charts for the player and position
st.subheader(f"Performance Trends for {selected_player} at {selected_position}")
chart_col1, chart_col2 = st.columns(2)

with chart_col1:
    fig = px.line(position_player_stats, x='Year', y='PointsPerGame', title='PPG')#line chart for points per game accross years
    st.plotly_chart(fig, use_container_width=True)

with chart_col2:
    fig2 = px.bar(position_player_stats, x='Year', y='AssistsPerGame', title='Assists')#bar  chart for points per game accross years
    st.plotly_chart(fig2, use_container_width=True)

#DIsplaying the number of positions and the popsitions the player has played in
selected_player_positions = df[df['Player'] == selected_player]['Position'].dropna().unique()
num_positions_player = len(selected_player_positions)
st.subheader(f"**Positions {selected_player}** has played in **{num_positions_player}**: {', '.join(sorted(selected_player_positions))}")

# Average stats for each position the player has played
st.subheader(f"Average Stats by Position for {selected_player}")
avg_stats_by_position = player_stats.groupby('Position')[['PointsPerGame', 'TotalReboundPerGame', 'AssistsPerGame']].mean().reset_index()
st.dataframe(avg_stats_by_position)

#--- Overall Career Metrics for the selected player ----
st.subheader(f"Career Summary: {selected_player}")
total_games = int(player_stats['GamesPlayed'].sum())
total_points = int((player_stats['PointsPerGame'] * player_stats['GamesPlayed']).sum())
total_assists = int((player_stats['AssistsPerGame'] * player_stats['GamesPlayed']).sum())
total_rebounds = int((player_stats['TotalReboundPerGame'] * player_stats['GamesPlayed']).sum())

metric_col1, metric_col2, metric_col3, metric_col4 = st.columns(4)
with metric_col1:
    st.metric("Games Played", f"{total_games}")
with metric_col2:
    st.metric("Total Points", f"{total_points}")
with metric_col3:
    st.metric("Total Assists", f"{total_assists}")
with metric_col4:
    st.metric("Total Rebounds", f"{total_rebounds}")

# --- Here we are displaying the player's best season according to points per game ---
st.subheader("🏆 Player Peak Season Highlight")
peak_row = player_stats.loc[player_stats['PointsPerGame'].idxmax()]
st.subheader(f"**Best PPG Season:** {peak_row['Year']} — **{round(peak_row['PointsPerGame'], 2)} PPG**")
st.markdown("---")

# --- Using Cascading Filters with multiselect options for Team Performance Overview ---
st.header("📊 Team Performance Overview")
selected_years = st.multiselect("Select Years", df['Year'].unique(), default=df['Year'].unique())  # Multiselect option for year
teams_in_years = df[df['Year'].isin(selected_years)]['Team'].unique()
selected_teams = st.selectbox("Select Teams", teams_in_years)  # Singleselect for teams
filtered_data = df[(df['Year'].isin(selected_years)) & (df['Team']==selected_teams)]
st.write(filtered_data)

# --- Chart of Team Performance Overview ---
st.subheader(f"Team {selected_teams} Performance Overview")
team_data = df[df['Team'] == selected_teams]
team_avg = team_data.groupby('Year')[['PointsPerGame', 'TotalReboundPerGame', 'AssistsPerGame','BlocksPerGame','PersonalFoulsPerGame','StealsPerGame']].sum().reset_index()
st.line_chart(team_avg.set_index('Year'))


# Conditional Content based on user action having content hidden by default
st.header("Click to see further information")
show_conditional = st.checkbox("Click", value=False)
if show_conditional:
    st.subheader("Conditional Content")
    with st.expander("Players with Multiple Positions"):#1. Players playing in multiple positions
        multi_position_players = df.groupby('Player')['Position'].nunique()
        multi_position_players = multi_position_players[multi_position_players > 1].sort_values(ascending=False)
        st.write(f"Total players with multiple positions: {len(multi_position_players)}")
        st.dataframe(multi_position_players.reset_index().rename(columns={'Position': 'Unique Positions'}))

    with st.expander("Compare Two Players"):#Statstical comparision of two players
        player1 = st.selectbox("Select First Player", df['Player'].unique(), key="p1")
        player2 = st.selectbox("Select Second Player", df['Player'].unique(), key="p2")
        
        player1_avg = df[df['Player'] == player1][['PointsPerGame', 'AssistsPerGame', 'OffensiveReboundPerGame','DefensiveReboundPerGame','StealsPerGame','BlocksPerGame','TurnoversPerGame','PersonalFoulsPerGame']].sum()
        player2_avg = df[df['Player'] == player2][['PointsPerGame', 'AssistsPerGame', 'OffensiveReboundPerGame','DefensiveReboundPerGame','StealsPerGame','BlocksPerGame','TurnoversPerGame','PersonalFoulsPerGame']].sum()
        
        comparison_df = pd.DataFrame([player1_avg, player2_avg], index=[player1, player2])
        st.write("Full Career Stats Comparison")
        st.dataframe(comparison_df)

    with st.expander("Career Progression of a Player"):#3. Player career progression
        player_career = st.selectbox("Select Player for Career View", df['Player'].unique())
        player_data = df[df['Player'] == player_career].sort_values(by='Year')
        st.line_chart(player_data.set_index('Year')[['PointsPerGame', 'TotalReboundPerGame', 'AssistsPerGame','BlocksPerGame','PersonalFoulsPerGame','StealsPerGame']])


# Interactive Data Table with filtering and sorting functionality
st.header("Interactive Data Table")

# Add filtering functionality
filtered_df = df  # Using original dataframe
for col in df.columns:
    if df[col].dtype == object:  # Filtering only columns with text data type
        unique_values = df[col].unique()
        selected_value = st.selectbox(f"Filter by {col}:", ['All'] + list(unique_values))
        if selected_value != 'All':
            filtered_df = filtered_df[filtered_df[col] == selected_value]

# SOrt functionalit
sort_column = st.selectbox("Sort by:", df.columns)
sort_order = st.radio("Sort Order:", ['Ascending', 'Descending'])
filtered_df = filtered_df.sort_values(by=sort_column, ascending=(sort_order == 'Ascending'))

# Display the filtered and sorted DataFrame
st.dataframe(filtered_df)

#Dynamic content based on user action
st.header("Dynamic Content")

st.subheader("🎯 Custom Player Score Configuration")
#Weights for the custom score
ppg_weight = st.slider("Weight for Points Per Game", 0.0, 1.0, 0.4)
rpg_weight = st.slider("Weight for Rebounds", 0.0, 1.0, 0.3)
apg_weight = st.slider("Weight for Assists", 0.0, 1.0, 0.3)

#Calculating based on custom scores
df['CustomScore'] = (df['PointsPerGame'] * ppg_weight +
                     df['TotalReboundPerGame'] * rpg_weight +
                     df['AssistsPerGame'] * apg_weight)

top_custom = df[['Player', 'CustomScore']].sort_values(by='CustomScore', ascending=False).head(10)
st.dataframe(top_custom)

#DIsplaying team offense and defense stats using bubble charts
st.markdown("##  Team Offense and Defense Stats")
tab = st.tabs(["📊 Team Defensive Stats", "📈 Team Offensive Stats"])

with tab[0]:
    st.subheader("🔵 Bubble Chart: Team Defensive Profile")

    # Team Average Defensive Stats by Defense metrics
    team_def_stats = df.groupby('Team')[['StealsPerGame', 'BlocksPerGame', 'DefensiveReboundPerGame']].mean().reset_index()


    fig_bubble = px.scatter(team_def_stats,x='StealsPerGame',y='BlocksPerGame',size='DefensiveReboundPerGame',hover_name='Team',title='Bubble Chart: Team Defensive Contributions',size_max=40,color='Team')
    st.plotly_chart(fig_bubble)
with tab[1]:
    st.subheader("🔴 Bubble Chart: Team Offensive Profile")

        # Average stats per team by Offense Metrics
    team_off_stats = df.groupby('Team')[['PointsPerGame', 'AssistsPerGame', 'OffensiveReboundPerGame']].mean().reset_index()

    
    def_bubble = px.scatter(team_off_stats,x='PointsPerGame',y='AssistsPerGame',size='OffensiveReboundPerGame',hover_name='Team',title='Bubble Chart: Team Offensive Contributions',size_max=40,color='Team')
    st.plotly_chart(def_bubble)



# Position based Offense and Defense Analysis
st.markdown("## 🧩 Position Based Analysis")
tabs = st.tabs(["⚔️ Offense", "🛡️ Defense"])

# ----------- Offense Radar Chart -----------
with tabs[0]:
    st.subheader("⚔️ Offensive Stats")

    selected_positions = st.multiselect(
        "Select Position(s)", df['Position'].unique(),
        default=[df['Position'].unique()[0]],
        key="offense_position"
    )

    offense_metrics = ['PointsPerGame', 'AssistsPerGame', 'FieldGoalsPerGame', '2Point', '3Point', 'FreeThrow', 'OffensiveReboundPerGame']# Offense Metrics
    selected_offense_metrics = st.multiselect(
        "Select Offensive Metrics", offense_metrics,
        default=['PointsPerGame', 'AssistsPerGame']
    )

    # Prepare data for radar chart
    radar_data = []
    for pos in selected_positions:
        pos_avg = df[df['Position'] == pos][selected_offense_metrics].mean()#Average Offense Stats
        radar_data.append(pd.DataFrame({
            'Metric': selected_offense_metrics,
            'Value': pos_avg.values,
            'Position': pos
        }))

    radar_df = pd.concat(radar_data) # Concatenate the dataframes for each position

    fig_radar_dynamic = px.line_polar(
        radar_df, r='Value', theta='Metric', color='Position',
        line_close=True,
        title=f"Radar Chart: Offensive Stats Comparison"
    )
    st.plotly_chart(fig_radar_dynamic)

    # 📊 Offense Summary Table according to position selection
    st.markdown(f"**Offensive Stats Summary:**")
    summary_df = df[df['Position'].isin(selected_positions)].groupby("Position")[selected_offense_metrics].mean()
    st.dataframe(summary_df.reset_index())


# ----------- Defense Radar Chart -----------
with tabs[1]:
    st.subheader("🛡️ Defensive Stats")

    selected_defense_positions = st.multiselect(
        "Select Position(s)", df['Position'].unique(),
        default=[df['Position'].unique()[0]],
        key="defense_position"
    )

    defense_metrics = ['DefensiveReboundPerGame', 'StealsPerGame', 'BlocksPerGame', 'TurnoversPerGame', 'PersonalFoulsPerGame']# Defense Metrics
    selected_defense_metrics = st.multiselect(
        "Select Defensive Metrics", defense_metrics,
        default=['BlocksPerGame', 'StealsPerGame']
    )

    # Prepare data for radar chart
    radar_def_data = []
    for pos in selected_defense_positions:
        dpos_avg = df[df['Position'] == pos][selected_defense_metrics].mean()
        radar_def_data.append(pd.DataFrame({
            'Metric': selected_defense_metrics,
            'Value': dpos_avg.values,
            'Position': pos
        }))

    radar_def_df = pd.concat(radar_def_data)# Concatenate the dataframes for each position
    fig_radar_defense = px.line_polar(
        radar_def_df, r='Value', theta='Metric', color='Position',
        line_close=True,
        title="Radar Chart: Defensive Stats Comparison"
    )
    st.plotly_chart(fig_radar_defense)

    # 📊 Defensive Summary Table according to position selection
    st.markdown("**Average Defensive Stats Summary:**")
    summary_def_df = df[df['Position'].isin(selected_defense_positions)].groupby("Position")[selected_defense_metrics].mean()
    st.dataframe(summary_def_df.reset_index())


# Key Summary Metrics and Insights
st.header("Summary Metrics & Insights")
tab1 = st.tabs(["📊 Key Summary Metrics", "📈 Key Insights"])
with tab1[0]:
    st.subheader("📊 Key Average Summary Metrics of the league from 1991-2021")
    col1, col2, col3, col4, col5, col6, col7, col8, col9 = st.columns(9)
    col1.metric("Points", f"{df['PointsPerGame'].mean():.2f}")
    col2.metric(" Rebounds", f"{df['TotalReboundPerGame'].mean():.2f}")
    col3.metric(" Assists", f"{df['AssistsPerGame'].mean():.2f}")
    col4.metric(" Steals", f"{df['StealsPerGame'].mean():.2f}")
    col5.metric(" Blocks", f"{df['BlocksPerGame'].mean():.2f}")
    col6.metric(" Turnovers", f"{df['TurnoversPerGame'].mean():.2f}")
    col7.metric(" Personal Fouls", f"{df['PersonalFoulsPerGame'].mean():.2f}")
    col8.metric(" 2 Pointers Scored", f"{df['2Point'].mean():.2f}")
    col9.metric(" 3 Pointers Scored", f"{df['3Point'].mean():.2f}") 

with tab1[1]:
    st.subheader("💡Insights ")
    st.markdown("""
                - Guards dominate in 3 pointers and assists while Forwards and Center excel in offense and defense.
                - Most players reach their peak performance in after 3-4 years.
                - Some Players have played in multiple positions highlighting their versatile playing style.
                - Defense oriented players usually have high blocks and steals in a game.
                """)
#Datasets used for the dashboard

st.header("Dataset Inventory")

#Data that was cleaned for dashboard
st.download_button(
    label="Dashboard Dataset",
    data=df.to_csv(index=False),
    file_name='dashboard_data.csv',
    mime='text/csv',
)

#Raw dataset link
st.markdown(f"""
    <div style='text-align: center; color: gray; font-size: 0.9rem'>
        📂 **Dataset Source:**  
        <a href='https://www.kaggle.com/datasets/vivovinco/19912021-nba-stats?select=players.csv' target='_blank'>
            Kaggle - 1991-2021 NBA Stats
        </a>
    </div>
""", unsafe_allow_html=True)

#A brief view of the raw dataset
st.expander("""A brief view of the raw dataset""").write(df)

#Download the raw dataset
st.download_button(
    label="Original Dataset",
    data=df.to_csv(index=False),
    file_name='players.csv',
    mime='text/csv',
)

