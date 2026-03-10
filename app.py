"""
dashboard/app.py
-----------------
Interactive Plotly Dash dashboard for NYC Music & Entertainment Analytics.
Simulates the kind of self-serve dashboard built for content, ad sales,
and business development teams at a media distribution platform.

Run: python dashboard/app.py
Open: http://localhost:8050
"""

import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import dash
from dash import dcc, html, Input, Output, callback
import os

# ── Load data ─────────────────────────────────────────────────────────────────
DATA_PATH = os.path.join(os.path.dirname(__file__), '..', 'data', 'master_dataset.csv')

try:
    df = pd.read_csv(DATA_PATH)
    print(f"Loaded {len(df):,} rows from master_dataset.csv")
except FileNotFoundError:
    # Fallback: generate minimal synthetic data for demo
    print("master_dataset.csv not found — generating demo data")
    np.random.seed(42)
    n = 800
    genres   = ['Music','Dance','Film/Video','Theater','Multi-Arts','Performance']
    boroughs = ['Manhattan','Brooklyn','Queens','Bronx','Staten Island']
    seasons  = ['Spring','Summer','Fall','Winter']
    platforms = ['YouTube','Roku','Samsung TV Plus','Amazon Prime Video','Pluto TV']

    df = pd.DataFrame({
        'genre'          : np.random.choice(genres, n),
        'borough'        : np.random.choice(boroughs, n),
        'season'         : np.random.choice(seasons, n),
        'platform'       : np.random.choice(platforms, n),
        'year'           : np.random.choice([2021, 2022, 2023], n),
        'views'          : np.random.randint(20000, 200000, n),
        'ad_revenue_usd' : np.random.uniform(200, 2000, n).round(2),
        'completion_rate': np.random.uniform(0.35, 0.75, n).round(3),
        'engagement_score': np.random.uniform(0.3, 0.9, n).round(3),
    })

# ── Colour palette (Vevo-inspired) ────────────────────────────────────────────
COLOURS = {
    'primary'  : '#1F3864',
    'secondary': '#E63946',
    'accent'   : '#457B9D',
    'bg'       : '#F8F9FA',
    'card'     : '#FFFFFF',
    'text'     : '#2D3436',
}

BOROUGH_COLORS = px.colors.sequential.Blues[2:]

# ── App setup ─────────────────────────────────────────────────────────────────
app = dash.Dash(
    __name__,
    title="NYC Music Analytics | Pace University Capstone",
    meta_tags=[{"name": "viewport", "content": "width=device-width, initial-scale=1"}]
)

# ── Layout ────────────────────────────────────────────────────────────────────
app.layout = html.Div(style={'backgroundColor': COLOURS['bg'], 'fontFamily': 'Inter, Arial, sans-serif'}, children=[

    # Header
    html.Div(style={
        'backgroundColor': COLOURS['primary'], 'padding': '24px 40px',
        'display': 'flex', 'justifyContent': 'space-between', 'alignItems': 'center'
    }, children=[
        html.Div([
            html.H1("🎵 NYC Music & Entertainment Analytics",
                    style={'color': 'white', 'margin': 0, 'fontSize': '22px', 'fontWeight': '700'}),
            html.P("Ad Revenue & Viewership Intelligence Dashboard — Pace University MS Data Science Capstone",
                   style={'color': '#9DB2CE', 'margin': '4px 0 0', 'fontSize': '13px'}),
        ]),
        html.Div([
            html.Span("LIVE DEMO", style={
                'backgroundColor': COLOURS['secondary'], 'color': 'white',
                'padding': '4px 12px', 'borderRadius': '20px', 'fontSize': '12px', 'fontWeight': '700'
            })
        ])
    ]),

    # Filters row
    html.Div(style={'padding': '20px 40px 0', 'display': 'flex', 'gap': '24px', 'flexWrap': 'wrap'}, children=[
        html.Div([
            html.Label("Borough", style={'fontWeight': '600', 'fontSize': '13px', 'color': COLOURS['text']}),
            dcc.Dropdown(
                id='borough-filter',
                options=[{'label': 'All Boroughs', 'value': 'ALL'}] +
                        [{'label': b, 'value': b} for b in sorted(df['borough'].unique())],
                value='ALL', clearable=False,
                style={'width': '200px', 'fontSize': '13px'}
            )
        ]),
        html.Div([
            html.Label("Genre", style={'fontWeight': '600', 'fontSize': '13px', 'color': COLOURS['text']}),
            dcc.Dropdown(
                id='genre-filter',
                options=[{'label': 'All Genres', 'value': 'ALL'}] +
                        [{'label': g, 'value': g} for g in sorted(df['genre'].unique())],
                value='ALL', clearable=False,
                style={'width': '200px', 'fontSize': '13px'}
            )
        ]),
        html.Div([
            html.Label("Season", style={'fontWeight': '600', 'fontSize': '13px', 'color': COLOURS['text']}),
            dcc.Dropdown(
                id='season-filter',
                options=[{'label': 'All Seasons', 'value': 'ALL'}] +
                        [{'label': s, 'value': s} for s in ['Spring','Summer','Fall','Winter']],
                value='ALL', clearable=False,
                style={'width': '180px', 'fontSize': '13px'}
            )
        ]),
    ]),

    # KPI cards
    html.Div(id='kpi-cards', style={'padding': '20px 40px', 'display': 'flex', 'gap': '20px'}),

    # Charts row 1
    html.Div(style={'padding': '0 40px', 'display': 'flex', 'gap': '20px', 'marginBottom': '20px'}, children=[
        html.Div(dcc.Graph(id='revenue-by-borough'), style={'flex': 1, 'backgroundColor': 'white', 'borderRadius': '8px', 'boxShadow': '0 1px 4px rgba(0,0,0,0.08)'}),
        html.Div(dcc.Graph(id='views-by-genre'), style={'flex': 1, 'backgroundColor': 'white', 'borderRadius': '8px', 'boxShadow': '0 1px 4px rgba(0,0,0,0.08)'}),
    ]),

    # Charts row 2
    html.Div(style={'padding': '0 40px', 'display': 'flex', 'gap': '20px', 'marginBottom': '20px'}, children=[
        html.Div(dcc.Graph(id='platform-share'), style={'flex': 1, 'backgroundColor': 'white', 'borderRadius': '8px', 'boxShadow': '0 1px 4px rgba(0,0,0,0.08)'}),
        html.Div(dcc.Graph(id='season-trend'), style={'flex': 1, 'backgroundColor': 'white', 'borderRadius': '8px', 'boxShadow': '0 1px 4px rgba(0,0,0,0.08)'}),
    ]),

    # Footer
    html.Div(style={'padding': '16px 40px', 'borderTop': f'1px solid #E0E0E0', 'color': '#999', 'fontSize': '12px'}, children=[
        "Data: NYC Open Data (Cultural Organizations + Permitted Events) + Simulated Engagement Signals  •  Pace University — MS Data Science Capstone  •  Built with Python, Plotly Dash"
    ])
])


# ── Callbacks ─────────────────────────────────────────────────────────────────
def filter_df(borough, genre, season):
    d = df.copy()
    if borough != 'ALL': d = d[d['borough'] == borough]
    if genre   != 'ALL': d = d[d['genre']   == genre]
    if season  != 'ALL': d = d[d['season']  == season]
    return d


@app.callback(Output('kpi-cards', 'children'),
              [Input('borough-filter','value'), Input('genre-filter','value'), Input('season-filter','value')])
def update_kpis(borough, genre, season):
    d = filter_df(borough, genre, season)
    kpis = [
        ("Total Views",          f"{d['views'].sum()/1e6:.1f}M",     "👁"),
        ("Total Ad Revenue",     f"${d['ad_revenue_usd'].sum():,.0f}", "💰"),
        ("Avg Completion Rate",  f"{d['completion_rate'].mean():.1%}", "✅"),
        ("Avg Engagement Score", f"{d['engagement_score'].mean():.3f}","📊"),
    ]
    cards = []
    for label, value, icon in kpis:
        cards.append(html.Div(style={
            'backgroundColor': 'white', 'borderRadius': '8px', 'padding': '16px 24px',
            'flex': 1, 'boxShadow': '0 1px 4px rgba(0,0,0,0.08)',
            'borderLeft': f'4px solid {COLOURS["primary"]}'
        }, children=[
            html.Div(f"{icon}  {label}", style={'fontSize': '12px', 'color': '#777', 'fontWeight': '600'}),
            html.Div(value, style={'fontSize': '26px', 'fontWeight': '700', 'color': COLOURS['primary'], 'marginTop': '6px'}),
        ]))
    return cards


@app.callback(Output('revenue-by-borough', 'figure'),
              [Input('borough-filter','value'), Input('genre-filter','value'), Input('season-filter','value')])
def borough_chart(borough, genre, season):
    d = filter_df(borough, genre, season)
    agg = d.groupby('borough')['ad_revenue_usd'].sum().sort_values(ascending=False).reset_index()
    fig = px.bar(agg, x='borough', y='ad_revenue_usd',
                 title='Ad Revenue by Borough',
                 color='ad_revenue_usd', color_continuous_scale='Blues',
                 labels={'ad_revenue_usd': 'Revenue (USD)', 'borough': ''})
    fig.update_layout(showlegend=False, coloraxis_showscale=False,
                      plot_bgcolor='white', paper_bgcolor='white',
                      font_family='Inter, Arial', title_font_size=14)
    return fig


@app.callback(Output('views-by-genre', 'figure'),
              [Input('borough-filter','value'), Input('genre-filter','value'), Input('season-filter','value')])
def genre_chart(borough, genre, season):
    d = filter_df(borough, genre, season)
    agg = d.groupby('genre')['views'].sum().sort_values(ascending=True).reset_index()
    fig = px.bar(agg, x='views', y='genre', orientation='h',
                 title='Total Views by Genre',
                 color='views', color_continuous_scale='Purples',
                 labels={'views': 'Total Views', 'genre': ''})
    fig.update_layout(showlegend=False, coloraxis_showscale=False,
                      plot_bgcolor='white', paper_bgcolor='white',
                      font_family='Inter, Arial', title_font_size=14)
    return fig


@app.callback(Output('platform-share', 'figure'),
              [Input('borough-filter','value'), Input('genre-filter','value'), Input('season-filter','value')])
def platform_chart(borough, genre, season):
    d = filter_df(borough, genre, season)
    agg = d.groupby('platform')['views'].sum().reset_index()
    fig = px.pie(agg, names='platform', values='views',
                 title='Viewership Share by Platform',
                 color_discrete_sequence=px.colors.sequential.Blues[1:])
    fig.update_traces(textposition='inside', textinfo='percent+label')
    fig.update_layout(showlegend=False, paper_bgcolor='white',
                      font_family='Inter, Arial', title_font_size=14)
    return fig


@app.callback(Output('season-trend', 'figure'),
              [Input('borough-filter','value'), Input('genre-filter','value'), Input('season-filter','value')])
def season_chart(borough, genre, season):
    d = filter_df(borough, genre, season)
    order = ['Spring','Summer','Fall','Winter']
    agg = d.groupby('season').agg(
        revenue=('ad_revenue_usd','sum'),
        views=('views','sum')
    ).reindex(order).reset_index()
    fig = make_subplots(specs=[[{"secondary_y": True}]])
    fig.add_trace(go.Bar(x=agg['season'], y=agg['revenue'], name='Revenue',
                         marker_color=COLOURS['primary']), secondary_y=False)
    fig.add_trace(go.Scatter(x=agg['season'], y=agg['views'], name='Views',
                             mode='lines+markers', line=dict(color=COLOURS['secondary'], width=2)),
                  secondary_y=True)
    fig.update_layout(title='Revenue & Views by Season', plot_bgcolor='white',
                      paper_bgcolor='white', font_family='Inter, Arial', title_font_size=14,
                      legend=dict(orientation='h', y=-0.15))
    fig.update_yaxes(title_text="Revenue (USD)", secondary_y=False)
    fig.update_yaxes(title_text="Views", secondary_y=True)
    return fig


if __name__ == '__main__':
    print("\n🎵 NYC Music Analytics Dashboard")
    print("   Open: http://localhost:8050\n")
    app.run(debug=True, port=8050)
