import polars as pl
import dash
from dash import dcc, html
import plotly.express as px
import plotly.io as pio

pio.templates.default = "plotly_dark"  # Template global

# Chargement minimal : toutes colonnes utiles pour tous les graphes
flights = pl.read_csv(
    r"C:\Users\pierr\Desktop\Projet_Avion\data\flightdelays_extracted\flights.csv",
    columns=["ARRIVAL_DELAY", "AIRLINE", "ARRIVAL_TIME", "DESTINATION_AIRPORT"]
)

# Ajoute colonne HOUR côté Polars
flights = flights.with_columns(
    (pl.col("ARRIVAL_TIME") // 100).cast(pl.Float64).alias("HOUR")
)

# --- Pie chart (proportion de vols en retard) ---
n_delayed = flights.filter(pl.col("ARRIVAL_DELAY") > 0).height
n_ontime = flights.filter(pl.col("ARRIVAL_DELAY") <= 0).height
pie_labels = ["En retard", "A l'heure ou en avance"]
pie_values = [n_delayed, n_ontime]
pie_chart = px.pie(
    names=pie_labels,
    values=pie_values,
    title="Proportion de vols en retard",
    color=pie_labels,
    color_discrete_map={
        "En retard": "red",
        "A l'heure ou en avance": "green"
    },
    hole=0.35
)

# --- Bar chart (retard moyen par compagnie) ---
delay_by_airline = (
    flights.group_by("AIRLINE")
    .agg(pl.col("ARRIVAL_DELAY").mean().alias("mean_delay"))
    .sort("mean_delay", descending=True)
    .head(10)
    .to_pandas()
)
bar_chart = px.bar(
    delay_by_airline,
    x="AIRLINE",
    y="mean_delay",
    labels={'x': "Compagnie aérienne", 'y': "Retard moyen (minutes)"},
    title="Top 10 compagnies les plus en retard",
    color="mean_delay",
    color_continuous_scale="Oranges"
)

# --- Bar chart (retard moyen par aéroport de destination) ---
delay_by_airport = (
    flights
    .group_by('DESTINATION_AIRPORT')
    .agg(pl.col('ARRIVAL_DELAY').mean().alias('mean_delay'))
    .sort('mean_delay', descending=True)
    .head(10)
    .to_pandas()
)
airport_chart = px.bar(
    delay_by_airport,
    x="DESTINATION_AIRPORT",
    y="mean_delay",
    labels={'DESTINATION_AIRPORT': 'Aéroport destination', 'mean_delay': 'Retard moyen (minutes)'},
    title="Top 10 aéroports avec le plus de retard moyen à l'arrivée",
    color="mean_delay",
    color_continuous_scale="Blues"
)

# --- Dash layout ---
app = dash.Dash(__name__)
app.layout = html.Div([
    html.H1("Dashboard Vols : Retards", style={"textAlign": "center", "color": "#FFDC00"}),
    dcc.Graph(figure=pie_chart),
    dcc.Graph(figure=bar_chart),
    dcc.Graph(figure=airport_chart)
])

if __name__ == "__main__":
    app.run(debug=True)
