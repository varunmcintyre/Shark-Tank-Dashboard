"""
shark_dash.py - a shark tank inspired dashboard

Tushan Dargan, John McCarthy, Varun McIntyre, Aiden Shymanski
DS3500 / Shark's Eye View
Final Project
April 1, 2023 / April 18, 2023
"""
import pandas as pd
from dash import Dash, dcc, html, Input, Output
import matplotlib.pyplot as plt
import plotly.graph_objects as go
import sankey as sk
from plotly.subplots import make_subplots

# Load in data
shark_df = pd.read_csv("SharkTankUS-dataset.csv", encoding='latin-1')  # encoding latin-1

# For the Sankey diagram and maybe other labels we should change values for 'Got Deal' column to Yes and No
shark_df.loc[shark_df['Got Deal'] == 1, 'Got Deal'] = 'Got Deal'
shark_df.loc[shark_df['Got Deal'] == 0, 'Got Deal'] = 'No Deal'
print(shark_df['Got Deal'])

app = Dash(__name__)

app.layout = html.Div([
    # Add title
    html.H1("Shark's-Eye View", style={"text-align": "center"}),
    html.H2("An interactive dashboard of Shark Tank US analytics", style={"text-align": "center"}),

    # Add line graph
    dcc.Graph(id="deal_amt_graph", style={'width': '100vw', 'height': '70vh'}),
    html.P("Select variable to analyze."),
    dcc.Dropdown(id="var_over_time", options=["Total Deal Amount", "Original Ask Amount",
                                              "Valuation Requested", "Total Deal Equity", "Deal Valuation",
                                              "Investment Amount Per Shark"], value="Total Deal Amount"),
    html.P("Select Range of Seasons:"),
    dcc.RangeSlider(id="season_range", min=1, max=12, step=1, value=[1, 12]),
    html.Br(),

    # Add Sankey diagram
    html.H3("Customizable Sankey Diagram"),
    dcc.Graph(id="shark_to_industry_graph", style={'width': '100vw', 'height': '70vh'}),

    html.P("Select What to Display in First Column of Sankey:"),
    dcc.Dropdown(id='sank_col1', options=['Industry', "Pitcher's Gender", "Pitcher's State",
                                          'Got Deal', 'Season Number', 'Number of Sharks in Deal'], value='Industry'),

    html.P("Select What to Display in Second Column of Sankey:"),
    dcc.Dropdown(id='sank_col2', options=['Industry', "Pitcher's Gender", "Pitcher's State",
                                          'Got Deal', 'Season Number', 'Number of Sharks in Deal'], value='Got Deal'),

    html.P("Select What to Display in Third Column of Sankey:"),
    dcc.Dropdown(id='sank_col3', options=['Industry', "Pitcher's Gender", "Pitcher's State",
                                          'Got Deal', 'Season Number', 'Number of Sharks in Deal'], value="Pitcher's Gender"),

    html.P("Select a minimum threshold of counts for Sankey diagram. To show all values, input 1."),
    dcc.Input(id="input_k", type="number", placeholder="Please Input an Integer", value=1, min=1, max=20),

    # Add Bar graphs
    html.H3("Investment Trends of Regular Sharks"),
    dcc.Tabs(id="tabs_input", value="barbara_corcoran", children=[
        dcc.Tab(label="Barbara Corcoran", value="barbara_corcoran"),
        dcc.Tab(label="Mark Cuban", value="mark_cuban"),
        dcc.Tab(label="Lori Greiner", value="lori_greiner"),
        dcc.Tab(label="Robert Herjavec", value="robert_herjavec"),
        dcc.Tab(label="Daymond John", value="daymond_john"),
        dcc.Tab(label="Kevin O Leary", value="kevin_oleary")
    ]),
    dcc.Graph(id="sharks_tabs_graph", style={'width': '100vw', 'height': '70vh'}),
    html.P("Graph total $ invested by industry or number of investments by industry."),
    dcc.RadioItems(id="total_or_nums", options=["Totals", "Number"], value="Totals")
])


# investment amount visualization per industry of each regular shark
@app.callback(
    Output("deal_amt_graph", "figure"),
    Input("var_over_time", "value"),
    Input("season_range", "value")
)
def total_deal_over_time(var_over_time, season_range):
    """ Display graph of total deal amount over each season by industry
    returns : deal_amt - the graph"""
    by_industry_df = shark_df.groupby(["Industry", "Season Number"])[var_over_time].mean().reset_index()
    # by_industry_df = by_industry_df.fillna(0)

    # go over the season range
    by_industry_df = by_industry_df.loc[(int(season_range[0]) <= by_industry_df["Season Number"])
                                        & (by_industry_df["Season Number"] <= int(season_range[1])), :]

    # Get list of all industries
    industries = shark_df.Industry.unique()

    deal_amt = go.Figure()
    for ind in industries:
        grouped = by_industry_df.loc[by_industry_df["Industry"] == ind, :]
        trace = go.Scatter(x=grouped["Season Number"], y=grouped[var_over_time], mode="lines", name=ind)
        deal_amt.add_traces(trace)
    deal_amt.update_layout(
        title=f"Average {var_over_time} Per Industry From Season {season_range[0]} to Season {season_range[1]}",
        xaxis_title="Season",
        yaxis_title=f"Average {var_over_time}"
    )

    return deal_amt


# Visualization for which sharks like which industries
@app.callback(
    Output("shark_to_industry_graph", "figure"),
    Input("sank_col1", "value"),
    Input("sank_col2", "value"),
    Input("sank_col3", "value"),
    Input("input_k", "value")
)
def shark_tank_sankey(sank_col1, sank_col2, sank_col3, input_k):
    """ Display sankey showing sharks, whether they took the deal, and which industry"""

    # assign user selections to columns variable
    sank_cols = [sank_col1, sank_col2, sank_col3]

    # call make_sankey function
    tank_sank = sk.make_sankey(shark_df, sank_cols, vals='count', k=input_k)

    # update title
    tank_sank.update_layout(
        title=f"{sank_col1}'s Relation to {sank_col2} and {sank_col3}",
    )
    
    return tank_sank

# sharks vis
def create_shark_vis(shark, vis_type):
    """ create graph of investment patterns for a particular shark. One vis will be number of investments, one will be
    total money invested both grouped by industry """
    # check for which shark we are doing
    # get columns we will need
    if shark == "barbara_corcoran":
        amount_col = "Barbara Corcoran Investment Amount"
    elif shark == "mark_cuban":
        amount_col = "Mark Cuban Investment Amount"
    elif shark == "lori_greiner":
        amount_col = "Lori Greiner Investment Amount"
    elif shark == "robert_herjavec":
        amount_col = "Robert Herjavec Investment Amount"
    elif shark == "daymond_john":
        amount_col = "Daymond John Investment Amount"
    else:
        amount_col = "Kevin O Leary Investment Amount"

    if vis_type == "Totals":
        df = shark_df.groupby("Industry")[amount_col].sum().reset_index()

        fig = go.Figure(data=[
            go.Bar(name="Investment Amount", x=df["Industry"], y=df[df.columns[-1]]),
        ])
        fig.update_layout(title="Total Money Invested by Industry", barmode="group")

    else:
        # only rows where this shark invested
        # df = shark_df.loc[shark_df[amount_col] > 0, :]
        df = shark_df.groupby("Industry").count().reset_index()

        fig = go.Figure(data=[
            go.Bar(name="Number of Investments", x=df["Industry"], y=df[amount_col], marker={"color": "orange"})
        ])
        fig.update_layout(title="Number of Investments by Industry", barmode="group")

    return fig


@app.callback(
    Output("sharks_tabs_graph", "figure"),
    Input("tabs_input", "value"),
    Input("total_or_nums", "value")
)
def investment_by_shark(tabs_input, total_or_nums):
    """ Display tabs for each shark showing investment amount and equity """
    fig = create_shark_vis(tabs_input, total_or_nums)

    return fig


app.run_server(debug=True)
