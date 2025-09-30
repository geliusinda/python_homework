from dash import Dash, dcc, html, Input, Output
import plotly.express as px
import plotly.data as pldata
import pandas as pd

app = Dash(__name__)
server = app.server

gap = pldata.gapminder()
countries = pd.Series(sorted(gap['country'].unique()))

app.layout = html.Div(
    [
        html.H2('GDP per Capita — Interactive'),
        dcc.Dropdown(
            id='country-dropdown',
            options=[{'label': c, 'value': c} for c in countries],
            value='Canada',
            clearable=False
        ),
        dcc.Graph(id='gdp-growth')
    ],
    style={'maxWidth': 900, 'margin': '40px auto'}
)

@app.callback(
    Output('gdp-growth', 'figure'),
    Input('country-dropdown', 'value')
)
def update_graph(country):
    sub = gap[gap['country'] == country].sort_values('year')
    return px.line(sub, x='year', y='gdpPercap',
                   title=f'GDP per Capita over Time — {country}',
                   markers=True,
                   labels={'year': 'Year', 'gdpPercap': 'GDP per Capita'})

if __name__ == '__main__':
    app.run(debug=True)
