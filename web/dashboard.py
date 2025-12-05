import dash
from dash import dcc, html, Input, Output, dash_table
import plotly.graph_objs as go
import plotly.express as px
import pandas as pd
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
from database.traffic_db import TrafficDatabase

class TrafficDashboard:
    def __init__(self):
        self.app = dash.Dash(__name__)
        self.db = TrafficDatabase()
        self.setup_layout()
        self.setup_callbacks()
    
    def setup_layout(self):
        """Setup dashboard layout"""
        self.app.layout = html.Div([
            html.H1("🚦 Smart Traffic Monitoring Dashboard", 
                   style={'textAlign': 'center', 'color': '#2c3e50', 'marginBottom': 30}),
            
            # Summary cards
            html.Div([
                html.Div([
                    html.H3("Total Vehicles", style={'color': '#3498db'}),
                    html.H2(id="total-vehicles", style={'color': '#2c3e50'})
                ], className="summary-card", style={'width': '23%', 'display': 'inline-block', 'margin': '1%', 'padding': '20px', 'backgroundColor': '#ecf0f1', 'borderRadius': '10px'}),
                
                html.Div([
                    html.H3("Avg Speed", style={'color': '#27ae60'}),
                    html.H2(id="avg-speed", style={'color': '#2c3e50'})
                ], className="summary-card", style={'width': '23%', 'display': 'inline-block', 'margin': '1%', 'padding': '20px', 'backgroundColor': '#ecf0f1', 'borderRadius': '10px'}),
                
                html.Div([
                    html.H3("Max Speed", style={'color': '#f39c12'}),
                    html.H2(id="max-speed", style={'color': '#2c3e50'})
                ], className="summary-card", style={'width': '23%', 'display': 'inline-block', 'margin': '1%', 'padding': '20px', 'backgroundColor': '#ecf0f1', 'borderRadius': '10px'}),
                
                html.Div([
                    html.H3("Violations", style={'color': '#e74c3c'}),
                    html.H2(id="violations", style={'color': '#2c3e50'})
                ], className="summary-card", style={'width': '23%', 'display': 'inline-block', 'margin': '1%', 'padding': '20px', 'backgroundColor': '#ecf0f1', 'borderRadius': '10px'})
            ]),
            
            # Charts
            html.Div([
                html.Div([
                    dcc.Graph(id="hourly-traffic-chart")
                ], style={'width': '50%', 'display': 'inline-block'}),
                
                html.Div([
                    dcc.Graph(id="speed-distribution-chart")
                ], style={'width': '50%', 'display': 'inline-block'})
            ]),
            
            # Violations table
            html.Div([
                html.H3("Recent Speed Violations", style={'color': '#e74c3c', 'marginTop': 30}),
                dash_table.DataTable(
                    id="violations-table",
                    columns=[
                        {"name": "Vehicle ID", "id": "vehicle_id"},
                        {"name": "Speed (km/h)", "id": "speed"},
                        {"name": "License Plate", "id": "license_plate"},
                        {"name": "Time", "id": "timestamp"},
                        {"name": "Location", "id": "location"}
                    ],
                    style_cell={'textAlign': 'left'},
                    style_header={'backgroundColor': '#e74c3c', 'color': 'white'},
                    style_data={'backgroundColor': '#f8f9fa'}
                )
            ], style={'margin': '20px'}),
            
            # Auto-refresh
            dcc.Interval(
                id='interval-component',
                interval=5*1000,  # Update every 5 seconds
                n_intervals=0
            )
        ])
    
    def setup_callbacks(self):
        """Setup dashboard callbacks"""
        @self.app.callback(
            [Output('total-vehicles', 'children'),
             Output('avg-speed', 'children'),
             Output('max-speed', 'children'),
             Output('violations', 'children'),
             Output('hourly-traffic-chart', 'figure'),
             Output('speed-distribution-chart', 'figure'),
             Output('violations-table', 'data')],
            [Input('interval-component', 'n_intervals')]
        )
        def update_dashboard(n):
            # Get summary data
            summary = self.db.get_traffic_summary(24)
            
            # Get hourly data
            hourly_data = self.db.get_hourly_traffic(7)
            
            # Get violations
            violations = self.db.get_speed_violations(20)
            
            # Create hourly traffic chart
            if hourly_data:
                df_hourly = pd.DataFrame(hourly_data)
                hourly_fig = px.bar(df_hourly, x='hour', y='count', 
                                   title='Hourly Traffic Volume',
                                   labels={'hour': 'Hour of Day', 'count': 'Vehicle Count'})
                hourly_fig.update_layout(showlegend=False)
            else:
                hourly_fig = go.Figure()
                hourly_fig.add_annotation(text="No data available", 
                                        xref="paper", yref="paper", x=0.5, y=0.5)
            
            # Create speed distribution chart
            if hourly_data:
                df_speed = pd.DataFrame(hourly_data)
                speed_fig = px.line(df_speed, x='hour', y='avg_speed',
                                   title='Average Speed by Hour',
                                   labels={'hour': 'Hour of Day', 'avg_speed': 'Speed (km/h)'})
                speed_fig.update_layout(showlegend=False)
            else:
                speed_fig = go.Figure()
                speed_fig.add_annotation(text="No data available", 
                                       xref="paper", yref="paper", x=0.5, y=0.5)
            
            return (
                f"{summary['total_vehicles']:,}",
                f"{summary['avg_speed']:.1f} km/h",
                f"{summary['max_speed']:.1f} km/h",
                f"{summary['violations']:,}",
                hourly_fig,
                speed_fig,
                violations
            )
    
    def run(self, debug=True, port=8050):
        """Run the dashboard"""
        print(f"Starting Traffic Dashboard on http://localhost:{port}")
        self.app.run(debug=debug, port=port)

def main():
    dashboard = TrafficDashboard()
    dashboard.run()

if __name__ == "__main__":
    main()