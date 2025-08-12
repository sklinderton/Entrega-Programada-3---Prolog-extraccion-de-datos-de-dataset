# Generador de Hechos Prolog para Datos de la NFL

Este programa procesa datos de la NFL (2009-2018) para generar hechos en Prolog que permiten realizar consultas sobre partidos, anotaciones y resultados.

## Requisitos previos

1. **Python 3.6 o superior**: [Descargar Python](https://www.python.org/downloads/)
2. **Dataset de la NFL**: Descargar de [Kaggle](https://www.kaggle.com/datasets/maxhorowitz/nftplaybyplay2009to2016?select=NFL+Play+by+Play+2009-2018+%28v5%29.csv) y guardar como `NFL Play by Play 2009-2018 (v5).csv` en el directorio del proyecto
3. **SWI-Prolog (opcional)**: Para ejecutar consultas localmente [Descargar SWI-Prolog](http://www.swi-prolog.org/Download.html)

## Instalación

1. Clonar el repositorio:

```bash
git clone https://github.com/tu_usuario/nfl-prolog.git
cd nfl-prolog
```

2. Instalar dependencias de Python:

```bash
pip install -r requirements.txt
```

## Uso

1. Ejecutar el programa principal:

```bash
python nfl_prolog_generator.py
```

2. Ingresar la temporada a analizar (2009-2018) cuando se solicite

3. El programa generará dos archivos:

   * `nfl_facts.pl`: Contiene los hechos Prolog
   * `nfl_queries.pl`: Contiene las consultas predefinidas

4. Para ejecutar consultas en SWI-Prolog:

```bash
swipl
?- ['nfl_facts.pl', 'nfl_queries.pl'].
```

## Consultas disponibles

1. **Todos los equipos ganadores:**

```prolog
?- equipos_ganadores.
```

2. **Equipos que ganaron por más de X puntos:**

```prolog
?- ganaron_por_mas_de(10).  % Ejemplo con 10 puntos
```

3. **Partidos con anotaciones de tipo específico:**

```prolog
?- partidos_con_anotacion(pass).  % Ejemplo para pases
```

4. **Partidos con múltiples field goals por equipo:**

```prolog
?- partidos_con_multiples_field_goals.
```

5. **Partidos con safety:**

```prolog
?- partidos_con_safety.
```

6. **Ganadores en fecha específica:**

```prolog
?- ganadores_en_fecha('2015-09-13').
```

## Estructura de hechos Prolog

### Partidos

```prolog
game(ID, Fecha, Visitante, Local).
```

### Jugadas de anotación

```prolog
scoring_play(ID, Cuarto, Equipo, Tipo).
```

### Resultados

```prolog
game_score(ID, PuntosVisitante, PuntosLocal).
```

## Requerimientos técnicos

### requirements.txt

```
pandas
```

## Notas importantes

* El programa solo procesa temporadas entre 2009-2018
* Asegúrese de tener el archivo CSV en el mismo directorio
* Las consultas se ejecutan en SWI-Prolog, no en Python
* Los nombres de equipos se normalizan para ser compatibles con Prolog (ej: "New England Patriots" → `new_england_patriots`)

## Ejemplo de salida

```prolog
% Partidos
game('200909100', '2009-09-10', tennessee_titans, pittsburgh_steelers).

% Anotaciones
scoring_play('200909100', 4, pittsburgh_steelers, field_goal).

% Puntuaciones
game_score('200909100', 10, 13).
```
