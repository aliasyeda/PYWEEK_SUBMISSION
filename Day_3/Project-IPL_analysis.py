
import pandas as pd
import numpy as np
from pathlib import Path

DATA_PATH = Path("ipl-matches.csv")  
OUT_DIR = Path("ipl_output")
OUT_DIR.mkdir(exist_ok=True)

def load_data(path=DATA_PATH):
    df = pd.read_csv(path)
    
    df.columns = [c.strip() for c in df.columns]
    return df

def preprocess(df):

    df = df.rename(columns={c: c.strip() for c in df.columns})

    if "Date" in df.columns:
        try:
            df["Date_parsed"] = pd.to_datetime(df["Date"], dayfirst=False, errors="coerce")
        except Exception:
            df["Date_parsed"] = pd.to_datetime(df["Date"], errors="coerce")
    
    possible_team_cols = ["Team1", "Team2", "TossWinner", "WinningTeam"]
    for col in possible_team_cols:
        if col in df.columns:
            df[col] = df[col].astype(str).str.strip()
    return df

def basic_summary(df):
    print("===== BASIC SUMMARY =====")
    print("Shape:", df.shape)
    print("Columns:", list(df.columns))
    print("\nSample rows:")
    print(df.head(3).to_string(index=False))
    # Missing values count
    print("\nMissing values per column:")
    print(df.isna().sum().sort_values(ascending=False).head(20))

def matches_per_season(df):
    if "Season" in df.columns:
        s = df["Season"].value_counts().sort_index()
        print("\nMatches per season:")
        print(s)
        s.to_csv(OUT_DIR / "matches_per_season.csv")
    else:
        print("Column 'Season' not found.")

def top_winners(df, top_n=10):
    if "WinningTeam" in df.columns:
        winners = df["WinningTeam"].value_counts().head(top_n)
        print(f"\nTop {top_n} teams by wins:")
        print(winners)
        winners.to_csv(OUT_DIR / "top_winners.csv")
    else:
        print("Column 'WinningTeam' not found.")

def toss_statistics(df):
    print("\nToss decisions distribution:")
    if "TossDecision" in df.columns:
        print(df["TossDecision"].value_counts())
        df["TossDecision"].value_counts().to_csv(OUT_DIR / "toss_decision_counts.csv")
    if "TossWinner" in df.columns:
        print("\nTop toss winners:")
        df["TossWinner"].value_counts().head(10).to_csv(OUT_DIR / "toss_winner_counts.csv")
        print(df["TossWinner"].value_counts().head(10))

def venues_and_cities(df):
    if "Venue" in df.columns:
        v = df["Venue"].value_counts().head(20)
        print("\nTop venues by matches hosted:")
        print(v)
        v.to_csv(OUT_DIR / "top_venues.csv")
    if "City" in df.columns:
        c = df["City"].value_counts().head(20)
        print("\nTop cities by matches hosted:")
        print(c)
        c.to_csv(OUT_DIR / "top_cities.csv")

def margin_analysis(df):
    
    if "Margin" in df.columns and "WonBy" in df.columns:
        
        margins = df[["WinningTeam", "WonBy", "Margin"]].copy()
        
        def parse_margin(row):
            try:
                return float(row["Margin"])
            except Exception:
                
                try:
                    digits = ''.join(ch for ch in str(row["Margin"]) if ch.isdigit())
                    return float(digits) if digits else np.nan
                except Exception:
                    return np.nan
        margins["Margin_num"] = margins["Margin"].apply(parse_margin)
        print("\nMargin stats (numeric where possible):")
        print(margins["Margin_num"].describe())
        margins.to_csv(OUT_DIR / "margins_parsed.csv", index=False)
    else:
        print("Margin/WonBy columns not found; skipping margin analysis.")

def head_to_head(df, team_a, team_b, season=None):
 
    possible_t1 = "Team1" if "Team1" in df.columns else None
    possible_t2 = "Team2" if "Team2" in df.columns else None
    if not possible_t1 or not possible_t2:
        print("Team1/Team2 columns not found; cannot compute head-to-head.")
        return None
    subset = df[((df[possible_t1] == team_a) & (df[possible_t2] == team_b)) |
                ((df[possible_t1] == team_b) & (df[possible_t2] == team_a))]
    if season:
        subset = subset[subset["Season"] == season]
    wins = subset["WinningTeam"].value_counts()
    print(f"\nHead-to-head ({team_a} vs {team_b}) matches: {len(subset)}")
    print("Wins:")
    print(wins)
    return subset, wins

def player_lists_summary(df):
   
    if "Team1Players" in df.columns and "Team2Players" in df.columns:
        
        import ast
        all_players = []
        for col in ["Team1Players", "Team2Players"]:
            for val in df[col].dropna():
                try:
                    items = ast.literal_eval(val)
                    if isinstance(items, list):
                        all_players.extend(items)
                except Exception:
                    
                    all_players.extend(str(val).replace("[","").replace("]","").split(","))
        players_series = pd.Series([p.strip().strip("'").strip('"') for p in all_players if str(p).strip()])
        print("\nTop players by occurrence in Player lists (approx):")
        top_players = players_series.value_counts().head(20)
        print(top_players)
        top_players.to_csv(OUT_DIR / "top_players_approx.csv")
    else:
        print("Team1Players/Team2Players not found or not usable for player summary.")

def season_wise_summary(df):
    if "Season" in df.columns and "WinningTeam" in df.columns:
        grouped = df.groupby("Season")["WinningTeam"].value_counts().unstack(fill_value=0)
        print("\nWins per team per season (pivot):")
        print(grouped.head())
        grouped.to_csv(OUT_DIR / "wins_per_team_per_season.csv")

def save_overview(df):
    
    cols_to_save = [c for c in ["Date_parsed", "Season", "Team1", "Team2", "Venue", "TossWinner", "TossDecision", "WinningTeam", "WonBy", "Margin"] if c in df.columns]
    df_overview = df[cols_to_save].copy()
    df_overview.to_csv(OUT_DIR / "overview.csv", index=False)

def run_all():
    df = load_data()
    df = preprocess(df)
    basic_summary(df)
    matches_per_season(df)
    top_winners(df)
    toss_statistics(df)
    venues_and_cities(df)
    margin_analysis(df)
    player_lists_summary(df)
    season_wise_summary(df)
    save_overview(df)
     
    print("\nAll done. Output CSVs saved to:", OUT_DIR.resolve())

if __name__ == "__main__":
    run_all()
