# SpaceX Launch Records Dashboard - Lassina Bamba
# Tableau de bord interactif : reussite de l'atterrissage du premier etage de Falcon 9
import pandas as pd
import plotly.express as px
from dash import Dash, dcc, html, Input, Output

# --- Donnees ---
spacex_df = pd.read_csv("spacex_launch_dash.csv")
max_payload = spacex_df['Payload Mass (kg)'].max()
min_payload = spacex_df['Payload Mass (kg)'].min()

# Meme code couleur que la carte Folium : vert = reussite, rouge = echec
COULEURS = {'Success': 'green', 'Failure': 'red'}
# Une couleur fixe par booster, pour qu'elle ne change pas quand on filtre
BOOSTERS = {'v1.0': 'gray', 'v1.1': 'orange', 'FT': 'royalblue', 'B4': 'purple', 'B5': 'deeppink'}

app = Dash(__name__)

# --- Mise en page : ce que l'utilisateur voit ---
app.layout = html.Div([
    html.H1('SpaceX Launch Records Dashboard',
            style={'textAlign': 'center', 'color': '#503D36', 'fontSize': 40}),

    # TASK 1 : liste deroulante pour choisir le site
    dcc.Dropdown(
        id='site-dropdown',
        options=[{'label': 'All Sites', 'value': 'ALL'}] +
                [{'label': s, 'value': s} for s in sorted(spacex_df['Launch Site'].unique())],
        value='ALL',
        placeholder='Select a Launch Site here',
        searchable=True),
    html.Br(),

    # TASK 2 : camembert
    dcc.Graph(id='success-pie-chart'),

    html.P('Payload range (Kg):'),
    # TASK 3 : curseur pour choisir la charge utile
    dcc.RangeSlider(
        id='payload-slider',
        min=0, max=10000, step=1000,
        marks={k: str(k) for k in range(0, 10001, 2500)},
        value=[min_payload, max_payload]),

    # TASK 4 : nuage de points
    dcc.Graph(id='success-payload-scatter-chart'),
])


# TASK 2 : quand le site change, on redessine le camembert
@app.callback(Output('success-pie-chart', 'figure'),
              Input('site-dropdown', 'value'))
def get_pie_chart(site):
    if site is None or site == 'ALL':
        # class vaut 1 ou 0 : la somme donne le nombre de reussites par site
        return px.pie(spacex_df, values='class', names='Launch Site',
                      title='Total Successful Launches by Site')
    df = spacex_df[spacex_df['Launch Site'] == site]
    resultats = df['class'].map({1: 'Success', 0: 'Failure'})
    return px.pie(names=resultats, color=resultats, color_discrete_map=COULEURS,
                  title=f'Success vs Failure for {site}')


# TASK 4 : quand le site OU la charge change, on redessine le nuage de points
@app.callback(Output('success-payload-scatter-chart', 'figure'),
              [Input('site-dropdown', 'value'),
               Input('payload-slider', 'value')])
def get_scatter_chart(site, charge):
    mini, maxi = charge
    df = spacex_df[spacex_df['Payload Mass (kg)'].between(mini, maxi)]
    titre = 'All Sites'
    if site is not None and site != 'ALL':
        df = df[df['Launch Site'] == site]
        titre = site
    return px.scatter(df, x='Payload Mass (kg)', y='class',
                      color='Booster Version Category',
                      color_discrete_map=BOOSTERS,
                      title=f'Payload vs Launch Outcome - {titre}')


# --- Resume dans le terminal : les chiffres pour les 5 questions du lab ---
def resume(colonne):
    t = spacex_df.groupby(colonne, observed=True)['class'].agg(vols='count', reussites='sum')
    t['taux_%'] = (100 * t['reussites'] / t['vols']).round(1)
    return t.sort_values('taux_%', ascending=False)


if __name__ == '__main__':
    tranches = pd.cut(spacex_df['Payload Mass (kg)'], range(0, 10001, 2000),
                      include_lowest=True).rename('Payload (kg)')
    print('\nPar site\n', resume('Launch Site'))
    print('\nPar tranche de charge\n', resume(tranches))
    print('\nPar version de booster\n', resume('Booster Version Category'), '\n')
    app.run(port=8050)
