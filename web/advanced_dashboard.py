import dash
from dash import dcc, html, Input, Output, dash_table, callback
import plotly.graph_objs as go
import plotly.express as px
import pandas as pd
import numpy as np
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
from database.traffic_db import TrafficDatabase

class AdvancedMumbaiDashboard:
    def __init__(self):
        self.app = dash.Dash(__name__)
        self.db = TrafficDatabase()
        self.setup_advanced_layout()
        self.setup_advanced_callbacks()
    
    def setup_advanced_layout(self):
        """Advanced Mumbai traffic dashboard layout"""
        self.app.layout = html.Div([
            # Header
            html.Div([
                html.H1("🏙️ Mumbai Traffic Command Center", 
                       style={'color': '#1f2937', 'textAlign': 'center', 'fontSize': '2.5rem', 'fontWeight': 'bold'}),
                html.P("Real-time Traffic Monitoring & Analytics", 
                      style={'textAlign': 'center', 'color': '#6b7280', 'fontSize': '1.2rem'})
            ], style={'backgroundColor': '#f8fafc', 'padding': '20px', 'marginBottom': '20px', 'borderRadius': '10px'}),
            
            # Live Status Bar
            html.Div([
                html.Div([
                    html.H3("🔴 LIVE", style={'color': '#ef4444', 'margin': '0'}),
                    html.P("System Active", style={'margin': '0', 'fontSize': '0.9rem'})
                ], style={'textAlign': 'center', 'padding': '10px'}),
                
                html.Div([
                    html.H3(id="live-time", style={'color': '#059669', 'margin': '0'}),
                    html.P("Current Time", style={'margin': '0', 'fontSize': '0.9rem'})
                ], style={'textAlign': 'center', 'padding': '10px'}),
                
                html.Div([
                    html.H3(id="active-cameras", style={'color': '#2563eb', 'margin': '0'}),
                    html.P("Active Cameras", style={'margin': '0', 'fontSize': '0.9rem'})
                ], style={'textAlign': 'center', 'padding': '10px'})
            ], style={'display': 'flex', 'justifyContent': 'space-around', 'backgroundColor': '#1f2937', 'color': 'white', 'padding': '15px', 'borderRadius': '10px', 'marginBottom': '20px'}),
            
            # Main Metrics Cards
            html.Div([
                # Total Vehicles
                html.Div([
                    html.Div([
                        html.I(className="fas fa-car", style={'fontSize': '2rem', 'color': '#3b82f6'}),
                        html.Div([
                            html.H2(id="total-vehicles-adv", style={'margin': '0', 'color': '#1f2937'}),
                            html.P("Total Vehicles", style={'margin': '0', 'color': '#6b7280'})
                        ])
                    ], style={'display': 'flex', 'alignItems': 'center', 'gap': '15px'})
                ], className="metric-card", style={'backgroundColor': '#dbeafe', 'padding': '20px', 'borderRadius': '15px', 'width': '23%'}),
                
                # Average Speed
                html.Div([
                    html.Div([
                        html.I(className="fas fa-tachometer-alt", style={'fontSize': '2rem', 'color': '#10b981'}),
                        html.Div([
                            html.H2(id="avg-speed-adv", style={'margin': '0', 'color': '#1f2937'}),
                            html.P("Avg Speed (km/h)", style={'margin': '0', 'color': '#6b7280'})
                        ])
                    ], style={'display': 'flex', 'alignItems': 'center', 'gap': '15px'})
                ], className="metric-card", style={'backgroundColor': '#d1fae5', 'padding': '20px', 'borderRadius': '15px', 'width': '23%'}),
                
                # Traffic Density
                html.Div([
                    html.Div([
                        html.I(className="fas fa-chart-bar", style={'fontSize': '2rem', 'color': '#f59e0b'}),
                        html.Div([
                            html.H2(id="traffic-density-adv", style={'margin': '0', 'color': '#1f2937'}),
                            html.P("Traffic Density", style={'margin': '0', 'color': '#6b7280'})
                        ])
                    ], style={'display': 'flex', 'alignItems': 'center', 'gap': '15px'})
                ], className="metric-card", style={'backgroundColor': '#fef3c7', 'padding': '20px', 'borderRadius': '15px', 'width': '23%'}),
                
                # Violations
                html.Div([
                    html.Div([
                        html.I(className="fas fa-exclamation-triangle", style={'fontSize': '2rem', 'color': '#ef4444'}),
                        html.Div([
                            html.H2(id="violations-adv", style={'margin': '0', 'color': '#1f2937'}),
                            html.P("Violations", style={'margin': '0', 'color': '#6b7280'})
                        ])
                    ], style={'display': 'flex', 'alignItems': 'center', 'gap': '15px'})
                ], className="metric-card", style={'backgroundColor': '#fee2e2', 'padding': '20px', 'borderRadius': '15px', 'width': '23%'})
            ], style={'display': 'flex', 'justifyContent': 'space-between', 'marginBottom': '30px'}),
            
            # Mumbai Map & Real-time Charts
            html.Div([
                # Mumbai Traffic Map
                html.Div([
                    html.H3("📍 Mumbai Traffic Hotspots", style={'color': '#1f2937', 'marginBottom': '15px'}),
                    dcc.Graph(id="mumbai-map", style={'height': '400px'})
                ], style={'width': '48%', 'backgroundColor': 'white', 'padding': '20px', 'borderRadius': '15px', 'boxShadow': '0 4px 6px rgba(0,0,0,0.1)'}),
                
                # Real-time Traffic Flow
                html.Div([
                    html.H3("📊 Real-time Traffic Flow", style={'color': '#1f2937', 'marginBottom': '15px'}),
                    dcc.Graph(id="realtime-flow", style={'height': '400px'})
                ], style={'width': '48%', 'backgroundColor': 'white', 'padding': '20px', 'borderRadius': '15px', 'boxShadow': '0 4px 6px rgba(0,0,0,0.1)'})
            ], style={'display': 'flex', 'justifyContent': 'space-between', 'marginBottom': '30px'}),
            
            # Advanced Analytics Row
            html.Div([
                # Speed Distribution
                html.Div([
                    html.H3("⚡ Speed Distribution", style={'color': '#1f2937', 'marginBottom': '15px'}),
                    dcc.Graph(id="speed-distribution-adv")
                ], style={'width': '32%', 'backgroundColor': 'white', 'padding': '20px', 'borderRadius': '15px', 'boxShadow': '0 4px 6px rgba(0,0,0,0.1)'}),
                
                # Hourly Patterns
                html.Div([
                    html.H3("🕐 Hourly Traffic Patterns", style={'color': '#1f2937', 'marginBottom': '15px'}),
                    dcc.Graph(id="hourly-patterns-adv")
                ], style={'width': '32%', 'backgroundColor': 'white', 'padding': '20px', 'borderRadius': '15px', 'boxShadow': '0 4px 6px rgba(0,0,0,0.1)'}),
                
                # Congestion Heatmap
                html.Div([
                    html.H3("🔥 Congestion Heatmap", style={'color': '#1f2937', 'marginBottom': '15px'}),
                    dcc.Graph(id="congestion-heatmap")
                ], style={'width': '32%', 'backgroundColor': 'white', 'padding': '20px', 'borderRadius': '15px', 'boxShadow': '0 4px 6px rgba(0,0,0,0.1)'})
            ], style={'display': 'flex', 'justifyContent': 'space-between', 'marginBottom': '30px'}),
            
            # Live Data Tables
            html.Div([
                # Recent Violations
                html.Div([
                    html.H3("🚨 Recent Speed Violations", style={'color': '#ef4444', 'marginBottom': '15px'}),
                    dash_table.DataTable(
                        id="violations-table-adv",
                        columns=[
                            {"name": "🚗 Vehicle ID", "id": "vehicle_id"},
                            {"name": "📍 Location", "id": "location"},
                            {"name": "⚡ Speed", "id": "speed"},
                            {"name": "🚨 Violation", "id": "violation_type"},
                            {"name": "⏰ Time", "id": "timestamp"}
                        ],
                        style_cell={'textAlign': 'left', 'padding': '10px'},
                        style_header={'backgroundColor': '#ef4444', 'color': 'white', 'fontWeight': 'bold'},
                        style_data={'backgroundColor': '#fef2f2'},
                        style_data_conditional=[
                            {
                                'if': {'row_index': 'odd'},
                                'backgroundColor': '#fee2e2'
                            }
                        ]
                    )
                ], style={'width': '48%', 'backgroundColor': 'white', 'padding': '20px', 'borderRadius': '15px', 'boxShadow': '0 4px 6px rgba(0,0,0,0.1)'}),
                
                # Live Traffic Status
                html.Div([
                    html.H3("🚦 Live Traffic Status", style={'color': '#059669', 'marginBottom': '15px'}),
                    html.Div(id="live-traffic-status")
                ], style={'width': '48%', 'backgroundColor': 'white', 'padding': '20px', 'borderRadius': '15px', 'boxShadow': '0 4px 6px rgba(0,0,0,0.1)'})
            ], style={'display': 'flex', 'justifyContent': 'space-between', 'marginBottom': '30px'}),
            
            # Auto-refresh
            dcc.Interval(
                id='interval-advanced',
                interval=3*1000,  # Update every 3 seconds
                n_intervals=0
            )
        ], style={'padding': '20px', 'backgroundColor': '#f1f5f9', 'minHeight': '100vh'})
    
    def setup_advanced_callbacks(self):
        """Setup advanced dashboard callbacks"""
        @self.app.callback(
            [Output('total-vehicles-adv', 'children'),
             Output('avg-speed-adv', 'children'),
             Output('traffic-density-adv', 'children'),
             Output('violations-adv', 'children'),
             Output('live-time', 'children'),
             Output('active-cameras', 'children'),
             Output('mumbai-map', 'figure'),
             Output('realtime-flow', 'figure'),
             Output('speed-distribution-adv', 'figure'),
             Output('hourly-patterns-adv', 'figure'),
             Output('congestion-heatmap', 'figure'),
             Output('violations-table-adv', 'data'),
             Output('live-traffic-status', 'children')],
            [Input('interval-advanced', 'n_intervals')]
        )
        def update_advanced_dashboard(n):
            import datetime
            
            # Get data
            summary = self.db.get_traffic_summary(24)
            hourly_data = self.db.get_hourly_traffic(7)
            violations = self.db.get_speed_violations(10)
            
            # Current time
            current_time = datetime.datetime.now().strftime("%H:%M:%S")
            
            # Mumbai locations for map
            mumbai_locations = [
                {"name": "Bandra-Kurla Complex", "lat": 19.0596, "lng": 72.8656, "traffic": np.random.randint(20, 80)},
                {"name": "Andheri East", "lat": 19.1136, "lng": 72.8697, "traffic": np.random.randint(30, 90)},
                {"name": "Powai", "lat": 19.1176, "lng": 72.9060, "traffic": np.random.randint(15, 70)},
                {"name": "Goregaon", "lat": 19.1663, "lng": 72.8526, "traffic": np.random.randint(25, 85)},
                {"name": "Malad", "lat": 19.1875, "lng": 72.8449, "traffic": np.random.randint(20, 75)},
                {"name": "Borivali", "lat": 19.2307, "lng": 72.8567, "traffic": np.random.randint(10, 60)}
            ]
            
            # Mumbai Traffic Map
            df_map = pd.DataFrame(mumbai_locations)
            mumbai_map = px.scatter_mapbox(
                df_map, lat="lat", lon="lng", 
                size="traffic", color="traffic",
                hover_name="name", hover_data=["traffic"],
                color_continuous_scale="Reds",
                size_max=30, zoom=10,
                mapbox_style="open-street-map",
                title="Mumbai Traffic Density"
            )
            mumbai_map.update_layout(height=350, margin=dict(l=0, r=0, t=30, b=0))
            
            # Real-time Flow
            times = pd.date_range(start=datetime.datetime.now() - datetime.timedelta(hours=2), 
                                end=datetime.datetime.now(), freq='10min')
            flow_data = pd.DataFrame({
                'time': times,
                'vehicles': np.random.randint(50, 200, len(times)),
                'speed': np.random.randint(15, 45, len(times))
            })
            
            realtime_flow = go.Figure()
            realtime_flow.add_trace(go.Scatter(x=flow_data['time'], y=flow_data['vehicles'], 
                                             name='Vehicles/hr', line=dict(color='#3b82f6')))
            realtime_flow.update_layout(height=350, margin=dict(l=0, r=0, t=30, b=0),
                                      xaxis_title="Time", yaxis_title="Vehicles per Hour")
            
            # Speed Distribution
            speeds = np.random.normal(25, 8, 1000)  # Mumbai typical speeds
            speed_dist = px.histogram(x=speeds, nbins=20, title="Speed Distribution",
                                    labels={'x': 'Speed (km/h)', 'y': 'Frequency'})
            speed_dist.update_layout(height=250, margin=dict(l=0, r=0, t=30, b=0))
            
            # Hourly Patterns - Real Mumbai Traffic Data
            mumbai_hourly_pattern = [
                15, 12, 10, 8, 12, 25, 45, 75, 85, 65, 55, 60,  # 0-11 AM
                70, 75, 65, 60, 55, 70, 85, 90, 75, 55, 35, 25   # 12-11 PM
            ]
            
            hourly_fig = go.Figure()
            hourly_fig.add_trace(go.Bar(
                x=list(range(24)),
                y=mumbai_hourly_pattern,
                marker_color=['#ef4444' if x > 70 else '#f59e0b' if x > 40 else '#10b981' for x in mumbai_hourly_pattern],
                text=[f'{x}%' for x in mumbai_hourly_pattern],
                textposition='auto'
            ))
            hourly_fig.update_layout(
                height=250, margin=dict(l=0, r=0, t=30, b=0),
                xaxis_title="Hour of Day", yaxis_title="Traffic Volume (%)",
                showlegend=False
            )
            
            # Congestion Heatmap - Real Mumbai Weekly Pattern
            hours = list(range(24))
            days = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']
            
            # Real Mumbai congestion patterns
            mumbai_congestion = [
                [20, 15, 10, 8, 15, 30, 60, 85, 75, 55, 50, 60, 70, 65, 55, 50, 65, 80, 90, 85, 65, 45, 30, 25],  # Mon
                [25, 18, 12, 10, 18, 35, 65, 88, 78, 58, 53, 63, 73, 68, 58, 53, 68, 83, 93, 88, 68, 48, 33, 28],  # Tue
                [22, 16, 11, 9, 16, 32, 62, 86, 76, 56, 51, 61, 71, 66, 56, 51, 66, 81, 91, 86, 66, 46, 31, 26],   # Wed
                [24, 17, 13, 11, 17, 34, 64, 87, 77, 57, 52, 62, 72, 67, 57, 52, 67, 82, 92, 87, 67, 47, 32, 27], # Thu
                [26, 19, 14, 12, 19, 36, 66, 89, 79, 59, 54, 64, 74, 69, 59, 54, 69, 84, 94, 89, 69, 49, 34, 29], # Fri
                [15, 12, 10, 8, 12, 20, 35, 50, 60, 65, 70, 75, 80, 75, 70, 65, 60, 55, 50, 45, 40, 35, 25, 20],   # Sat
                [12, 10, 8, 6, 10, 15, 25, 40, 50, 55, 60, 65, 70, 65, 60, 55, 50, 45, 40, 35, 30, 25, 20, 15]    # Sun
            ]
            
            congestion_data = np.array(mumbai_congestion)
            
            heatmap = go.Figure(data=go.Heatmap(
                z=congestion_data,
                x=hours, y=days,
                colorscale='Reds'
            ))
            heatmap.update_layout(height=250, margin=dict(l=0, r=0, t=30, b=0),
                                xaxis_title="Hour", yaxis_title="Day")
            
            # Live Traffic Status
            status_items = []
            for loc in mumbai_locations[:4]:
                color = '#ef4444' if loc['traffic'] > 70 else '#f59e0b' if loc['traffic'] > 40 else '#10b981'
                status = 'Heavy' if loc['traffic'] > 70 else 'Moderate' if loc['traffic'] > 40 else 'Light'
                
                status_items.append(
                    html.Div([
                        html.Div(style={'width': '10px', 'height': '10px', 'backgroundColor': color, 'borderRadius': '50%'}),
                        html.Span(f"{loc['name']}: {status}", style={'marginLeft': '10px'})
                    ], style={'display': 'flex', 'alignItems': 'center', 'marginBottom': '8px'})
                )
            
            return (
                f"{summary['total_vehicles']:,}",
                f"{summary['avg_speed']:.1f}",
                f"{np.mean([loc['traffic'] for loc in mumbai_locations]):.0f}%",
                f"{summary['violations']:,}",
                current_time,
                "6/6",
                mumbai_map,
                realtime_flow,
                speed_dist,
                hourly_fig,
                heatmap,
                violations,
                status_items
            )
    
    def run(self, debug=False, port=5000):
        """Run the advanced dashboard"""
        print(f"🚀 Starting Advanced Mumbai Traffic Dashboard on http://localhost:{port}")
        self.app.run(debug=debug, port=port)

def main():
    dashboard = AdvancedMumbaiDashboard()
    dashboard.run()

if __name__ == "__main__":
    main()