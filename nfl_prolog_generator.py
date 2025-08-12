import pandas as pd
from datetime import datetime
import os

def load_dataset(file_path='NFL Play by Play 2009-2018 (v5).csv'):
    try:
        df = pd.read_csv(file_path, low_memory=False)
        print("Dataset cargado. Verificando columnas...")
        
        # Columnas requeridas
        required_columns = [
            'game_id', 'game_date', 'away_team', 'home_team', 'total_away_score', 'total_home_score', 
            'posteam', 'play_type', 'qtr', 'touchdown', 'field_goal_result', 'extra_point_result'
        ]
        missing_columns = [col for col in required_columns if col not in df.columns]
        if missing_columns:
            raise ValueError(f"Faltan columnas en el dataset: {missing_columns}")
        
        # Crear columna 'season' a partir de 'game_date'
        df['game_date'] = pd.to_datetime(df['game_date'], errors='coerce')
        df['season'] = df['game_date'].dt.year
        
        return df
    except FileNotFoundError:
        raise FileNotFoundError(f"No se encontró el archivo: {file_path}")
    except Exception as e:
        raise Exception(f"Error al cargar dataset: {str(e)}")

def get_season():
    season = input("Ingrese la temporada a analizar (2009-2018): ")
    while season not in [str(year) for year in range(2009, 2019)]:
        print("Temporada inválida. Debe estar entre 2009 y 2018.")
        season = input("Ingrese la temporada a analizar (2009-2018): ")
    return int(season)

def clean_team_name(team_name):
    if pd.isnull(team_name):
        return 'unknown'
    # Limpiar nombre para átomo Prolog válido
    return team_name.replace(" ", "_").replace(".", "").replace("-", "_").lower()

def extract_games(df, season):
    # Obtener partidos únicos para la temporada
    game_cols = ['game_id', 'game_date', 'away_team', 'home_team', 'total_away_score', 'total_home_score']
    games = df[df['season'] == season][game_cols].drop_duplicates(subset=['game_id'])
    
    facts = []
    for _, row in games.iterrows():
        game_id = str(row['game_id'])
        date = row['game_date'].strftime('%Y-%m-%d') if pd.notnull(row['game_date']) else 'unknown'
        away_team = clean_team_name(row['away_team'])
        home_team = clean_team_name(row['home_team'])
        facts.append(f"game('{game_id}', '{date}', {away_team}, {home_team}).")
    return facts

def extract_scoring_plays(df, season):
    # Filtrar solo jugadas que fueron anotaciones exitosas
    cond = (
        ((df['play_type'] == 'run') & (df['touchdown'] == 1)) |
        ((df['play_type'] == 'pass') & (df['touchdown'] == 1)) |
        ((df['play_type'] == 'field_goal') & (df['field_goal_result'] == 'made')) |
        ((df['play_type'] == 'extra_point') & (df['extra_point_result'] == 'good')) |
        (df['play_type'] == 'safety')
    )
    
    scoring_plays = df[(df['season'] == season) & cond]
    facts = []
    
    for _, row in scoring_plays.iterrows():
        game_id = str(row['game_id'])
        quarter = int(row['qtr']) if pd.notnull(row['qtr']) else 0
        scoring_team = clean_team_name(row['posteam'])
        play_type = row['play_type'].replace(" ", "_")
        facts.append(f"scoring_play('{game_id}', {quarter}, {scoring_team}, {play_type}).")
    
    return facts

def generate_score_facts(df, season):
    # Hechos de puntuación por partido
    score_cols = ['game_id', 'total_away_score', 'total_home_score']
    scores = df[df['season'] == season][score_cols].drop_duplicates(subset=['game_id'])
    
    facts = []
    for _, row in scores.iterrows():
        game_id = str(row['game_id'])
        away_score = int(row['total_away_score']) if pd.notnull(row['total_away_score']) else 0
        home_score = int(row['total_home_score']) if pd.notnull(row['total_home_score']) else 0
        facts.append(f"game_score('{game_id}', {away_score}, {home_score}).")
    
    return facts

def generate_prolog_file(facts, filename="nfl_facts.pl"):
    with open(filename, 'w') as f:
        f.write("% Hechos generados automáticamente\n\n")
        f.write("% Partidos (game(ID, Fecha, Visitante, Local))\n")
        for fact in facts:
            if fact.startswith("game("):
                f.write(fact + '\n')
        
        f.write("\n% Jugadas de anotación (scoring_play(ID, Cuarto, Equipo, Tipo))\n")
        for fact in facts:
            if fact.startswith("scoring_play("):
                f.write(fact + '\n')
        
        f.write("\n% Puntuaciones (game_score(ID, PuntosVisitante, PuntosLocal))\n")
        for fact in facts:
            if fact.startswith("game_score("):
                f.write(fact + '\n')
    
    print(f"Archivo Prolog generado: {os.path.abspath(filename)}")
    return filename

def generate_prolog_queries(queries_file="nfl_queries.pl"):
    queries = f"""
% Consulta 1: Todos los equipos locales o visitantes que ganaron
equipos_ganadores :-
    findall(Team, (
        game(GameID, _, AwayTeam, HomeTeam),
        game_score(GameID, AwayScore, HomeScore),
        (AwayScore > HomeScore, Team = AwayTeam ; 
         HomeScore > AwayScore, Team = HomeTeam)
    ), Winners),
    write('Equipos ganadores: '), write(Winners), nl.

% Consulta 2: Equipos que ganaron por más de X puntos
ganaron_por_mas_de(X) :-
    findall(Team, (
        game(GameID, _, AwayTeam, HomeTeam),
        game_score(GameID, AwayScore, HomeScore),
        (AwayScore > HomeScore, Diff is AwayScore - HomeScore, Diff > X, Team = AwayTeam ; 
         HomeScore > AwayScore, Diff is HomeScore - AwayScore, Diff > X, Team = HomeTeam)
    ), Winners),
    write('Equipos que ganaron por más de '), write(X), write(' puntos: '), write(Winners), nl.

% Consulta 3: Partidos con anotaciones de tipo específico
partidos_con_anotacion(Tipo) :-
    findall(GameID, scoring_play(GameID, _, _, Tipo), Games),
    sort(Games, UniqueGames),
    write('Partidos con anotaciones tipo '), write(Tipo), write(': '), write(UniqueGames), nl.

% Consulta 4: Partidos con más de 1 field goal por equipo
partidos_con_multiples_field_goals :-
    findall(GameID, (
        game(GameID, _, AwayTeam, HomeTeam),
        findall(_, scoring_play(GameID, _, AwayTeam, field_goal), FGsAway),
        length(FGsAway, CountAway), CountAway > 1,
        findall(_, scoring_play(GameID, _, HomeTeam, field_goal), FGsHome),
        length(FGsHome, CountHome), CountHome > 1
    ), Games),
    write('Partidos con más de 1 field goal por equipo: '), write(Games), nl.

% Consulta 5: Partidos con safety
partidos_con_safety :-
    findall(GameID, scoring_play(GameID, _, _, safety), Games),
    write('Partidos con safety: '), write(Games), nl.

% Consulta 6: Ganadores en fecha específica
ganadores_en_fecha(Fecha) :-
    findall(Team, (
        game(GameID, Fecha, AwayTeam, HomeTeam),
        game_score(GameID, AwayScore, HomeScore),
        (AwayScore > HomeScore, Team = AwayTeam ; 
         HomeScore > AwayScore, Team = HomeTeam)
    ), Winners),
    write('Ganadores en fecha '), write(Fecha), write(': '), write(Winners), nl.
"""
    
    with open(queries_file, 'w') as f:
        f.write(queries)
    
    print(f"Archivo de consultas Prolog generado: {os.path.abspath(queries_file)}")
    return queries_file

def main():
    try:
        file_path = "NFL Play by Play 2009-2018 (v5).csv"
        print(f"Cargando dataset: {file_path}")
        df = load_dataset(file_path)
        
        season = get_season()
        print(f"\nProcesando temporada {season}...")
        
        # Extraer hechos
        game_facts = extract_games(df, season)
        scoring_facts = extract_scoring_plays(df, season)
        score_facts = generate_score_facts(df, season)
        
        # Combinar todos los hechos
        all_facts = game_facts + scoring_facts + score_facts
        
        # Generar archivo Prolog
        prolog_file = generate_prolog_file(all_facts)
        
        # Generar archivo de consultas Prolog
        queries_file = generate_prolog_queries()
        
        print("\n" + "="*50)
        print("INSTRUCCIONES PARA EJECUTAR CONSULTAS")
        print("="*50)
        print("\nPara ejecutar las consultas, siga estos pasos:")
        print("1. Instale SWI-Prolog: http://www.swi-prolog.org/Download.html")
        print("2. Abra una terminal en el directorio actual")
        print("3. Inicie SWI-Prolog: swipl")
        print("4. Cargue los hechos y consultas: ['nfl_facts.pl', 'nfl_queries.pl'].")
        print("\nEjemplos de consultas:")
        print("  ?- equipos_ganadores.")
        print("  ?- ganaron_por_mas_de(10).")
        print("  ?- partidos_con_anotacion(pass).")
        print("  ?- partidos_con_multiples_field_goals.")
        print("  ?- partidos_con_safety.")
        print("  ?- ganadores_en_fecha('2015-09-13').")
        
    except Exception as e:
        print(f"\nError en ejecución: {str(e)}")

if __name__ == "__main__":
    main()