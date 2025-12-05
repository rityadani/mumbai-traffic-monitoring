import dash
from dash import dcc, html, Input, Output, callback
import plotly.graph_objs as go
import plotly.express as px
import pandas as pd
import numpy as np
import sys
import os
import time
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
from database.traffic_db import TrafficDatabase

class LiveMapsDashboard:
    def __init__(self):
        self.app = dash.Dash(__name__)
        self.db = TrafficDatabase()
        self.setup_live_layout()
        self.setup_live_callbacks()
        
        # Mumbai live locations with real coordinates
        self.mumbai_live_locations = [
            {"name": "Bandra-Kurla Complex", "lat": 19.0596, "lng": 72.8656, "type": "business"},
            {"name": "Andheri East", "lat": 19.1136, "lng": 72.8697, "type": "commercial"},
            {"name": "Powai", "lat": 19.1176, "lng": 72.9060, "type": "residential"},
            {"name": "Goregaon", "lat": 19.1663, "lng": 72.8526, "type": "mixed"},
            {"name": "Malad", "lat": 19.1875, "lng": 72.8449, "type": "residential"},
            {"name": "Borivali", "lat": 19.2307, "lng": 72.8567, "type": "suburban"},
            {"name": "Dadar", "lat": 19.0176, "lng": 72.8562, "type": "central"},
            {"name": "Lower Parel", "lat": 19.0138, "lng": 72.8308, "type": "business"},
            {"name": "Worli", "lat": 19.0176, "lng": 72.8118, "type": "upscale"},
            {"name": "Bandra West", "lat": 19.0544, "lng": 72.8406, "type": "upscale"}
        ]
    
    def setup_live_layout(self):
        """Live maps dashboard layout"""
        self.app.layout = html.Div([
            # Header
            html.Div([
                html.H1("🗺️ Mumbai Live Traffic Maps", 
                       style={'color': '#1f2937', 'textAlign': 'center', 'fontSize': '2.5rem'}),
                html.P("Real-time Traffic Monitoring with Interactive Maps", 
                      style={'textAlign': 'center', 'color': '#6b7280', 'fontSize': '1.2rem'})
            ], style={'backgroundColor': '#f8fafc', 'padding': '20px', 'marginBottom': '20px', 'borderRadius': '10px'}),
            
            # Live Status
            html.Div([
                html.Div([
                    html.H3("🔴 LIVE", style={'color': '#ef4444', 'margin': '0'}),
                    html.P(id="live-status", style={'margin': '0', 'fontSize': '0.9rem'})
                ], style={'textAlign': 'center', 'padding': '10px'}),
                
                html.Div([
                    html.H3(id="total-locations", style={'color': '#059669', 'margin': '0'}),
                    html.P("Active Locations", style={'margin': '0', 'fontSize': '0.9rem'})
                ], style={'textAlign': 'center', 'padding': '10px'}),
                
                html.Div([
                    html.H3(id="avg-congestion", style={'color': '#2563eb', 'margin': '0'}),
                    html.P("Avg Congestion", style={'margin': '0', 'fontSize': '0.9rem'})
                ], style={'textAlign': 'center', 'padding': '10px'})
            ], style={'display': 'flex', 'justifyContent': 'space-around', 'backgroundColor': '#1f2937', 'color': 'white', 'padding': '15px', 'borderRadius': '10px', 'marginBottom': '20px'}),
            
            # Main Live Map
            html.Div([
                html.H3("🌍 Live Mumbai Traffic Map", style={'color': '#1f2937', 'marginBottom': '15px'}),
                dcc.Graph(id="live-mumbai-map", style={'height': '600px'})
            ], style={'backgroundColor': 'white', 'padding': '20px', 'borderRadius': '15px', 'boxShadow': '0 4px 6px rgba(0,0,0,0.1)', 'marginBottom': '20px'}),
            
            # Live Data Row
            html.Div([
                # Route Status
                html.Div([
                    html.H3("🛣️ Live Route Status", style={'color': '#1f2937', 'marginBottom': '15px'}),
                    html.Div(id="live-route-status")
                ], style={'width': '48%', 'backgroundColor': 'white', 'padding': '20px', 'borderRadius': '15px', 'boxShadow': '0 4px 6px rgba(0,0,0,0.1)'}),
                
                # Traffic Incidents
                html.Div([
                    html.H3("🚨 Live Traffic Incidents", style={'color': '#ef4444', 'marginBottom': '15px'}),
                    html.Div(id="live-incidents")
                ], style={'width': '48%', 'backgroundColor': 'white', 'padding': '20px', 'borderRadius': '15px', 'boxShadow': '0 4px 6px rgba(0,0,0,0.1)'})
            ], style={'display': 'flex', 'justifyContent': 'space-between', 'marginBottom': '20px'}),
            
            # Live Charts Row
            html.Div([
                # Real-time Speed Chart
                html.Div([
                    html.H3("⚡ Real-time Speed Monitoring", style={'color': '#1f2937', 'marginBottom': '15px'}),
                    dcc.Graph(id="live-speed-chart")
                ], style={'width': '48%', 'backgroundColor': 'white', 'padding': '20px', 'borderRadius': '15px', 'boxShadow': '0 4px 6px rgba(0,0,0,0.1)'}),
                
                # Live Density Chart
                html.Div([
                    html.H3("📊 Live Traffic Density", style={'color': '#1f2937', 'marginBottom': '15px'}),
                    dcc.Graph(id="live-density-chart")
                ], style={'width': '48%', 'backgroundColor': 'white', 'padding': '20px', 'borderRadius': '15px', 'boxShadow': '0 4px 6px rgba(0,0,0,0.1)'})
            ], style={'display': 'flex', 'justifyContent': 'space-between', 'marginBottom': '20px'}),
            
            # Auto-refresh every 2 seconds
            dcc.Interval(
                id='live-interval',
                interval=2*1000,  # Update every 2 seconds
                n_intervals=0
            )
        ], style={'padding': '20px', 'backgroundColor': '#f1f5f9', 'minHeight': '100vh'})
    
    def get_live_traffic_data(self):
        """Generate live traffic data"""
        import datetime
        current_hour = datetime.datetime.now().hour
        
        live_data = []
        for location in self.mumbai_live_locations:
            # Simulate realistic traffic based on time and location type
            base_congestion = self.get_location_congestion(location, current_hour)
            
            # Add some randomness for live feel
            congestion = max(5, min(95, base_congestion + np.random.randint(-10, 10)))
            speed = max(5, 60 - (congestion * 0.6))
            
            live_data.append({
                **location,
                'congestion': congestion,
                'speed': speed,
                'vehicles': int(congestion * 2),
                'status': self.get_traffic_status(congestion)
            })
        
        return live_data
    
    def get_location_congestion(self, location, hour):
        """Get realistic congestion based on location type and time"""
        # Base patterns by location type
        patterns = {
            'business': [20, 15, 10, 8, 15, 30, 60, 85, 75, 55, 60, 70, 75, 70, 65, 60, 70, 85, 90, 80, 60, 40, 30, 25],
            'commercial': [25, 20, 15, 12, 18, 35, 65, 80, 70, 60, 65, 75, 80, 75, 70, 65, 75, 80, 85, 75, 55, 35, 30, 28],
            'residential': [15, 12, 10, 8, 12, 25, 45, 70, 60, 45, 40, 45, 50, 45, 40, 35, 50, 70, 80, 70, 50, 30, 20, 18],
            'mixed': [22, 18, 14, 11, 16, 32, 58, 78, 68, 52, 55, 62, 68, 62, 58, 52, 62, 78, 85, 78, 58, 38, 28, 24],
            'suburban': [18, 15, 12, 10, 14, 28, 50, 65, 55, 40, 35, 40, 45, 40, 35, 30, 45, 65, 75, 65, 45, 25, 20, 20],
            'central': [30, 25, 20, 15, 20, 40, 70, 90, 85, 70, 75, 80, 85, 80, 75, 70, 80, 90, 95, 85, 65, 45, 35, 32],
            'upscale': [20, 16, 12, 10, 14, 28, 55, 75, 65, 50, 55, 65, 70, 65, 60, 55, 65, 75, 80, 75, 55, 35, 25, 22]
        }
        
        return patterns.get(location['type'], patterns['mixed'])[hour]
    
    def get_traffic_status(self, congestion):
        """Get traffic status based on congestion"""
        if congestion >= 80:
            return "Heavy"
        elif congestion >= 50:
            return "Moderate"
        elif congestion >= 25:
            return "Light"
        else:
            return "Free Flow"
    
    def setup_live_callbacks(self):
        """Setup live dashboard callbacks"""
        @self.app.callback(
            [Output('live-mumbai-map', 'figure'),
             Output('live-status', 'children'),
             Output('total-locations', 'children'),
             Output('avg-congestion', 'children'),
             Output('live-route-status', 'children'),
             Output('live-incidents', 'children'),
             Output('live-speed-chart', 'figure'),
             Output('live-density-chart', 'figure')],
            [Input('live-interval', 'n_intervals')]
        )
        def update_live_dashboard(n):
            import datetime
            
            # Get live data
            live_data = self.get_live_traffic_data()
            df_live = pd.DataFrame(live_data)
            
            # Live Mumbai Map
            live_map = px.scatter_mapbox(
                df_live, lat="lat", lon="lng", 
                size="vehicles", color="congestion",
                hover_name="name", 
                hover_data={"speed": True, "status": True, "congestion": True},
                color_continuous_scale="RdYlGn_r",
                size_max=40, zoom=11,
                mapbox_style="open-street-map",
                title="Live Mumbai Traffic"
            )
            
            # Add route lines between major locations
            for i in range(len(live_data)-1):
                live_map.add_trace(go.Scattermapbox(
                    mode="lines",
                    lon=[live_data[i]['lng'], live_data[i+1]['lng']],
                    lat=[live_data[i]['lat'], live_data[i+1]['lat']],
                    line=dict(width=3, color='rgba(255,0,0,0.3)'),
                    showlegend=False
                ))
            
            live_map.update_layout(
                height=550, margin=dict(l=0, r=0, t=30, b=0),
                mapbox=dict(center=dict(lat=19.0760, lon=72.8777))
            )
            
            # Live status
            current_time = datetime.datetime.now().strftime("%H:%M:%S")
            avg_congestion = df_live['congestion'].mean()
            
            # Route Status
            route_items = []
            for location in live_data[:6]:
                color = '#ef4444' if location['congestion'] > 70 else '#f59e0b' if location['congestion'] > 40 else '#10b981'
                
                route_items.append(
                    html.Div([
                        html.Div(style={'width': '12px', 'height': '12px', 'backgroundColor': color, 'borderRadius': '50%'}),
                        html.Div([
                            html.Strong(location['name']),
                            html.Br(),
                            html.Span(f"{location['speed']:.0f} km/h • {location['status']}", 
                                     style={'fontSize': '0.9rem', 'color': '#6b7280'})
                        ], style={'marginLeft': '10px'})
                    ], style={'display': 'flex', 'alignItems': 'center', 'marginBottom': '12px', 'padding': '8px', 'backgroundColor': '#f9fafb', 'borderRadius': '8px'})
                )
            
            # Live Incidents
            incidents = [
                {"location": "Western Express Highway", "type": "Heavy Traffic", "time": "2 min ago"},
                {"location": "Bandra-Worli Sea Link", "type": "Slow Moving", "time": "5 min ago"},
                {"location": "Eastern Express Highway", "type": "Lane Closure", "time": "8 min ago"}
            ]
            
            incident_items = []
            for incident in incidents:
                incident_items.append(
                    html.Div([
                        html.Div("🚨", style={'fontSize': '1.2rem', 'marginRight': '10px'}),
                        html.Div([
                            html.Strong(incident['location']),
                            html.Br(),
                            html.Span(f"{incident['type']} • {incident['time']}", 
                                     style={'fontSize': '0.9rem', 'color': '#6b7280'})
                        ])
                    ], style={'display': 'flex', 'alignItems': 'center', 'marginBottom': '12px', 'padding': '8px', 'backgroundColor': '#fef2f2', 'borderRadius': '8px'})
                )
            
            # Live Speed Chart
            times = pd.date_range(start=datetime.datetime.now() - datetime.timedelta(minutes=30), 
                                end=datetime.datetime.now(), freq='2min')
            speed_data = []
            for location in live_data[:3]:
                speeds = [location['speed'] + np.random.randint(-5, 5) for _ in times]
                speed_data.append(go.Scatter(
                    x=times, y=speeds, 
                    name=location['name'][:15],
                    mode='lines+markers'
                ))
            
            speed_chart = go.Figure(data=speed_data)
            speed_chart.update_layout(
                height=300, margin=dict(l=0, r=0, t=30, b=0),
                xaxis_title="Time", yaxis_title="Speed (km/h)",
                legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
            )
            
            # Live Density Chart with more Mumbai data
            mumbai_density_data = [
                {"location": "Western Express Highway", "density": 85, "vehicles": 450, "speed": 18},
                {"location": "Eastern Express Highway", "density": 78, "vehicles": 380, "speed": 22},
                {"location": "Bandra-Worli Sea Link", "density": 65, "vehicles": 280, "speed": 35},
                {"location": "SV Road", "density": 90, "vehicles": 520, "speed": 12},
                {"location": "LBS Road", "density": 82, "vehicles": 410, "speed": 16},
                {"location": "JVLR", "density": 70, "vehicles": 320, "speed": 28},
                {"location": "Andheri-Kurla Road", "density": 88, "vehicles": 480, "speed": 14},
                {"location": "Mahim Causeway", "density": 75, "vehicles": 350, "speed": 25},
                {"location": "Dadar TT Circle", "density": 95, "vehicles": 580, "speed": 8},
                {"location": "Haji Ali Junction", "density": 80, "vehicles": 390, "speed": 20}
            ]
            
            df_density = pd.DataFrame(mumbai_density_data)
            
            density_chart = go.Figure()
            
            density_chart.add_trace(go.Bar(
                x=df_density['location'],
                y=df_density['density'],
                name='Traffic Density (%)',
                marker_color=['#dc2626' if x > 85 else '#ea580c' if x > 70 else '#65a30d' if x > 50 else '#16a34a' for x in df_density['density']],
                text=[f'{x}%<br>{y} vehicles<br>{z} km/h' for x, y, z in zip(df_density['density'], df_density['vehicles'], df_density['speed'])],
                textposition='auto'
            ))
            
            density_chart.update_layout(
                height=300, margin=dict(l=0, r=0, t=30, b=0),
                xaxis_tickangle=-45, showlegend=False,
                title="Live Mumbai Traffic Density",
                xaxis_title="Mumbai Roads & Junctions",
                yaxis_title="Traffic Density (%)"
            )
            
            return (
                live_map,
                f"System Active • {current_time}",
                f"{len(live_data)}",
                f"{avg_congestion:.0f}%",
                route_items,
                incident_items,
                speed_chart,
                density_chart
            )
    
    def run(self, debug=False, port=5000):
        """Run live maps dashboard"""
        print(f"🗺️ Starting Live Mumbai Maps Dashboard on http://localhost:{port}")
        self.app.run(debug=debug, port=port)

def main():
    dashboard = LiveMapsDashboard()
    dashboard.run()

if __name__ == "__main__":
    main()