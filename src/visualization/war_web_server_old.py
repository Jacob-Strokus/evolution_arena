#!/usr/bin/env python3
"""
War Simulation Web Server
Real-time web interface for the 4-team evolutionary war simulation
"""

from flask import Flask, render_template_string
from flask_socketio import SocketIO, emit
import json
import time
import threading
from typing import Dict, List, Any

class WarSimulationWebServer:
    """Advanced web server for 4-team war simulation visualization"""
    
    def __init__(self, war_simulation):
        self.app = Flask(__name__)
        self.app.config['SECRET_KEY'] = 'war_simulation_key'
        
        # Enhanced SocketIO setup
        self.socketio = SocketIO(self.app, cors_allowed_origins="*")
        
        self.war_simulation = war_simulation
        self.running = False
        self.simulation_speed = 150  # milliseconds between updates
        self.step_count = 0
        self.battle_log = []
        
        self.setup_routes()
        self.setup_socket_events()
    
    def setup_routes(self):
        """Setup web routes"""
        
        @self.app.route('/')
        def index():
            return render_template_string(self.get_html_template())
    
    def setup_socket_events(self):
        """Setup WebSocket event handlers for war simulation"""
        
        @self.socketio.on('connect')
        def handle_connect():
            print('🛡️ Client connected to War Arena')
            emit('status', {'message': 'Connected to War Simulation Arena'})
            # Send initial battlefield data
            war_data = self.get_war_data()
            emit('war_update', war_data)
        
        @self.socketio.on('disconnect')
        def handle_disconnect():
            print('⚔️ Client disconnected from War Arena')
        
        @self.socketio.on('start_war')
        def handle_start():
            print('🔥 Starting war simulation...')
            if not self.running:
                self.start_war_loop()
                emit('war_started', {'status': 'started'})
            else:
                emit('status', {'message': 'War already in progress'})
        
        @self.socketio.on('stop_war')
        def handle_stop():
            print('🏳️ Stopping war simulation...')
            self.running = False
            emit('war_stopped', {'status': 'stopped'})
        
        @self.socketio.on('set_speed')
        def handle_speed_change(data):
            self.simulation_speed = max(50, min(1000, data.get('speed', 150)))
            print(f'⚡ War speed set to {self.simulation_speed}ms')
            emit('status', {'message': f'War speed: {self.simulation_speed}ms'})
        
        @self.socketio.on('inspect_warrior')
        def handle_warrior_inspection(data):
            warrior_id = data.get('warrior_id')
            print(f'🔍 Inspecting warrior {warrior_id}')
            warrior_data = self.get_warrior_details(warrior_id)
            if warrior_data:
                emit('warrior_details', warrior_data)
            else:
                emit('status', {'message': f'Warrior {warrior_id} not found'})
        
        @self.socketio.on('next_generation')
        def handle_next_generation():
            print('🧬 Triggering evolution...')
            if hasattr(self.war_simulation, 'evolve_population'):
                # Ensure environment is initialized before evolution
                if not self.war_simulation.environment:
                    print('🏗️ Initializing war environment before evolution...')
                    self.war_simulation.initialize_war()
                
                self.war_simulation.evolve_population()
                emit('evolution_complete', {'generation': self.war_simulation.generation})
        
        @self.socketio.on('get_team_stats')
        def handle_team_stats():
            stats = self.get_detailed_team_stats()
            emit('team_statistics', stats)
    
    def get_war_data(self):
        """Get current war simulation state"""
        if not hasattr(self.war_simulation, 'environment') or not self.war_simulation.environment:
            return self.get_empty_war_data()
        
        env = self.war_simulation.environment
        
        # Get warriors by team
        teams_data = {
            'blue_team': {'x': [], 'y': [], 'health': [], 'energy': [], 'ids': [], 'kills': [], 'traits': []},
            'red_team': {'x': [], 'y': [], 'health': [], 'energy': [], 'ids': [], 'kills': [], 'traits': []},
            'green_team': {'x': [], 'y': [], 'health': [], 'energy': [], 'ids': [], 'kills': [], 'traits': []},
            'yellow_team': {'x': [], 'y': [], 'health': [], 'energy': [], 'ids': [], 'kills': [], 'traits': []}
        }
        
        # Process warriors
        for warrior in env.warriors:
            if not warrior.is_alive:
                continue
                
            team_key = warrior.team_type.value
            if team_key in teams_data:
                teams_data[team_key]['x'].append(warrior.position.x)
                teams_data[team_key]['y'].append(warrior.position.y)
                teams_data[team_key]['health'].append(warrior.health)
                teams_data[team_key]['energy'].append(warrior.energy)
                teams_data[team_key]['ids'].append(warrior.id)
                teams_data[team_key]['kills'].append(warrior.kills)
                teams_data[team_key]['traits'].append(warrior.special_traits)
        
        # Process food sources
        food_data = {'x': [], 'y': [], 'energy_value': []}
        for food in env.food_sources:
            if food.is_available:
                food_data['x'].append(food.position.x)
                food_data['y'].append(food.position.y)
                food_data['energy_value'].append(food.energy_value)
        
        # Get territories
        territories_data = {}
        for team_type, territory in env.territories.items():
            territories_data[team_type.value] = territory
        
        # Get war statistics
        war_stats = env.get_war_stats()
        
        return {
            'step': env.time_step,
            'generation': getattr(self.war_simulation, 'generation', 1),
            'teams': teams_data,
            'food': food_data,
            'territories': territories_data,
            'stats': war_stats,
            'environment_size': {'width': env.width, 'height': env.height},
            'battle_log': self.battle_log[-10:]  # Last 10 battle events
        }
    
    def get_empty_war_data(self):
        """Return empty war data structure"""
        return {
            'step': 0,
            'generation': 1,
            'teams': {
                'blue_team': {'x': [], 'y': [], 'health': [], 'energy': [], 'ids': [], 'kills': [], 'traits': []},
                'red_team': {'x': [], 'y': [], 'health': [], 'energy': [], 'ids': [], 'kills': [], 'traits': []},
                'green_team': {'x': [], 'y': [], 'health': [], 'energy': [], 'ids': [], 'kills': [], 'traits': []},
                'yellow_team': {'x': [], 'y': [], 'health': [], 'energy': [], 'ids': [], 'kills': [], 'traits': []}
            },
            'food': {'x': [], 'y': [], 'energy_value': []},
            'territories': {},
            'stats': {'teams': {}, 'total_warriors': 0},
            'environment_size': {'width': 400, 'height': 400},
            'battle_log': []
        }
    
    def get_warrior_details(self, warrior_id):
        """Get detailed information about a specific warrior"""
        if not hasattr(self.war_simulation, 'environment') or not self.war_simulation.environment:
            return None
        
        # Find the warrior by ID
        target_warrior = None
        for warrior in self.war_simulation.environment.warriors:
            if warrior.id == warrior_id:
                target_warrior = warrior
                break
        
        if not target_warrior:
            return None
        
        # Extract warrior information
        warrior_details = {
            'id': target_warrior.id,
            'team': target_warrior.team_type.value,
            'position': {'x': target_warrior.position.x, 'y': target_warrior.position.y},
            'health': target_warrior.health,
            'max_health': target_warrior.max_health,
            'energy': target_warrior.energy,
            'max_energy': target_warrior.max_energy,
            'age': target_warrior.age,
            'generation': getattr(target_warrior, 'generation', 1),
            'kills': target_warrior.kills,
            'damage': target_warrior.damage,
            'armor': target_warrior.armor,
            'speed': target_warrior.speed,
            'vision_range': target_warrior.vision_range,
            'special_traits': target_warrior.special_traits,
            'combat_stats': {
                'battles_won': target_warrior.battles_won,
                'battles_lost': target_warrior.battles_lost,
                'damage_dealt': target_warrior.damage_dealt,
                'damage_taken': target_warrior.damage_taken,
                'combat_experience': target_warrior.combat_experience
            }
        }
        
        # Add neural network information if available
        if hasattr(target_warrior, 'brain') and target_warrior.brain is not None:
            # Get neural network weights and structure
            neural_info = {
                'fitness_score': target_warrior.brain.fitness_score,
                'input_size': target_warrior.brain.config.input_size,
                'hidden_size': target_warrior.brain.config.hidden_size,
                'output_size': target_warrior.brain.config.output_size,
                'decisions_made': getattr(target_warrior.brain, 'decisions_made', 0)
            }
            
            # Try to get current sensory inputs
            try:
                if hasattr(target_warrior, 'get_war_sensory_inputs'):
                    sensory_inputs = target_warrior.get_war_sensory_inputs(self.war_simulation.environment)
                    neural_info['sensory_inputs'] = sensory_inputs[:10]  # First 10 for display
                else:
                    neural_info['sensory_inputs'] = [0] * 10
            except:
                neural_info['sensory_inputs'] = [0] * 10
            
            warrior_details['neural_network'] = neural_info
        
        return warrior_details
    
    def get_detailed_team_stats(self):
        """Get comprehensive team statistics"""
        if not hasattr(self.war_simulation, 'statistics'):
            return {}
        
        stats = self.war_simulation.statistics
        if not stats.generation_stats:
            return {}
        
        latest_stats = stats.generation_stats[-1]
        
        # Add evolution history
        evolution_data = {
            'generation_history': [],
            'trait_evolution': {'blue_team': [], 'red_team': [], 'green_team': [], 'yellow_team': []}
        }
        
        for gen_stat in stats.generation_stats[-10:]:  # Last 10 generations
            evolution_data['generation_history'].append({
                'generation': gen_stat['generation'],
                'team_counts': gen_stat['team_counts'],
                'performance': gen_stat['team_performance']
            })
        
        return {
            'current_generation': latest_stats,
            'evolution_history': evolution_data
        }
    
    def start_war_loop(self):
        """Start the war simulation update loop"""
        self.running = True
        
        # Ensure environment is initialized before starting the loop
        if not self.war_simulation.environment:
            print('🏗️ Initializing war environment before starting simulation...')
            self.war_simulation.initialize_war()
        
        def war_update_loop():
            while self.running:
                try:
                    # Run one simulation step
                    if hasattr(self.war_simulation, 'environment') and self.war_simulation.environment:
                        winner = self.war_simulation.environment.step()
                        
                        # Update fitness for all warriors
                        for warrior in self.war_simulation.environment.warriors:
                            if warrior.is_alive and hasattr(warrior, 'update_war_fitness'):
                                warrior.update_war_fitness(self.war_simulation.environment)
                        
                        # Check for generation victory
                        if winner:
                            self.battle_log.append({
                                'type': 'generation_victory',
                                'winner': winner.value,
                                'step': self.war_simulation.environment.time_step,
                                'timestamp': time.time()
                            })
                            self.socketio.emit('generation_complete', {
                                'winner': winner.value,
                                'generation': self.war_simulation.generation
                            })
                    
                    # Send updated data to clients
                    war_data = self.get_war_data()
                    self.socketio.emit('war_update', war_data)
                    
                    self.step_count += 1
                    time.sleep(self.simulation_speed / 1000.0)
                    
                except Exception as e:
                    print(f"Error in war update loop: {e}")
                    time.sleep(0.1)
        
        # Start the update thread
        update_thread = threading.Thread(target=war_update_loop, daemon=True)
        update_thread.start()
    
    def get_html_template(self):
        """Return the HTML template for the war simulation interface"""
        return '''
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>🛡️ Evolution Arena - 4-Team War Simulation ⚔️</title>
    <script src="https://cdnjs.cloudflare.com/ajax/libs/socket.io/4.0.1/socket.io.js"></script>
    <script src="https://cdnjs.cloudflare.com/ajax/libs/d3/7.0.0/d3.min.js"></script>
    <style>
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            margin: 0;
            padding: 20px;
            background: linear-gradient(135deg, #1a1a2e 0%, #16213e 50%, #0f3460 100%);
            color: white;
            min-height: 100vh;
        }
        
        .container {
            max-width: 1400px;
            margin: 0 auto;
        }
        
        .header {
            text-align: center;
            margin-bottom: 30px;
        }
        
        .header h1 {
            font-size: 2.5em;
            margin: 0;
            text-shadow: 2px 2px 4px rgba(0,0,0,0.5);
            background: linear-gradient(45deg, #ff6b6b, #4ecdc4, #45b7d1, #f9ca24);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            animation: glow 2s ease-in-out infinite alternate;
        }
        
        @keyframes glow {
            from { filter: drop-shadow(0 0 10px rgba(255,255,255,0.3)); }
            to { filter: drop-shadow(0 0 20px rgba(255,255,255,0.6)); }
        }
        
        .controls {
            background: rgba(255, 255, 255, 0.1);
            padding: 20px;
            border-radius: 15px;
            margin-bottom: 20px;
            display: flex;
            justify-content: center;
            align-items: center;
            gap: 15px;
            flex-wrap: wrap;
            backdrop-filter: blur(10px);
            border: 1px solid rgba(255,255,255,0.2);
        }
        
        button {
            color: white;
            border: none;
            padding: 12px 24px;
            border-radius: 25px;
            cursor: pointer;
            font-size: 16px;
            font-weight: bold;
            transition: all 0.3s ease;
            box-shadow: 0 4px 15px rgba(0, 0, 0, 0.3);
        }
        
        button:hover {
            transform: translateY(-2px);
            box-shadow: 0 6px 20px rgba(0, 0, 0, 0.4);
        }
        
        #startWarBtn {
            background: linear-gradient(45deg, #ff6b6b, #ee5a52);
        }
        
        #stopWarBtn {
            background: linear-gradient(45deg, #f44336, #d32f2f);
        }
        
        #evolveBtn {
            background: linear-gradient(45deg, #4ecdc4, #44a08d);
        }
        
        .main-content {
            display: grid;
            grid-template-columns: 2fr 1fr;
            gap: 20px;
        }
        
        .battlefield {
            background: rgba(255, 255, 255, 0.95);
            border-radius: 15px;
            padding: 20px;
            color: #333;
            box-shadow: 0 8px 32px rgba(0, 0, 0, 0.2);
        }
        
        .stats-panel {
            background: rgba(255, 255, 255, 0.1);
            border-radius: 15px;
            padding: 20px;
            backdrop-filter: blur(10px);
            border: 1px solid rgba(255,255,255,0.2);
        }
        
        #war-canvas {
            border: 3px solid #333;
            border-radius: 10px;
            background: #1a1a1a;
            max-width: 100%;
            height: auto;
        }
        
        .team-stats {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 15px;
            margin-bottom: 20px;
        }
        
        .team-card {
            background: rgba(255,255,255,0.1);
            border-radius: 10px;
            padding: 15px;
            border-left: 4px solid;
        }
        
        .team-blue { border-left-color: #4ecdc4; }
        .team-red { border-left-color: #ff6b6b; }
        .team-green { border-left-color: #50fa7b; }
        .team-yellow { border-left-color: #f9ca24; }
        
        .team-name {
            font-weight: bold;
            font-size: 1.1em;
            margin-bottom: 8px;
        }
        
        .stat-row {
            display: flex;
            justify-content: space-between;
            margin: 4px 0;
        }
        
        .battle-log {
            background: rgba(0,0,0,0.3);
            border-radius: 10px;
            padding: 15px;
            max-height: 200px;
            overflow-y: auto;
            font-family: monospace;
            font-size: 0.9em;
        }
        
        .log-entry {
            margin: 5px 0;
            padding: 5px;
            border-radius: 5px;
            background: rgba(255,255,255,0.1);
        }
        
        .warrior-details {
            position: fixed;
            top: 50%;
            left: 50%;
            transform: translate(-50%, -50%);
            background: rgba(30, 30, 30, 0.95);
            border-radius: 15px;
            padding: 20px;
            max-width: 500px;
            max-height: 70vh;
            overflow-y: auto;
            z-index: 1000;
            backdrop-filter: blur(10px);
            border: 2px solid rgba(255,255,255,0.3);
            display: none;
        }
        
        .close-btn {
            position: absolute;
            top: 10px;
            right: 15px;
            background: none;
            border: none;
            color: white;
            font-size: 24px;
            cursor: pointer;
        }
        
        .trait-bar {
            width: 100%;
            height: 15px;
            background: rgba(255,255,255,0.2);
            border-radius: 7px;
            overflow: hidden;
            margin: 5px 0;
        }
        
        .trait-fill {
            height: 100%;
            background: linear-gradient(90deg, #ff6b6b, #4ecdc4);
            transition: width 0.3s ease;
        }
        
        .speed-control {
            display: flex;
            align-items: center;
            gap: 10px;
        }
        
        input[type="range"] {
            width: 150px;
        }
        
        .generation-info {
            text-align: center;
            background: rgba(255,255,255,0.1);
            padding: 10px;
            border-radius: 10px;
            margin-bottom: 15px;
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🛡️ Evolution Arena ⚔️</h1>
            <p>4-Team Neural Network War Simulation</p>
        </div>
        
        <div class="controls">
            <button id="startWarBtn">🔥 Start War</button>
            <button id="stopWarBtn">🏳️ Stop War</button>
            <button id="evolveBtn">🧬 Next Generation</button>
            <div class="speed-control">
                <label>⚡ Speed:</label>
                <input type="range" id="speedSlider" min="50" max="500" value="150">
                <span id="speedValue">150ms</span>
            </div>
        </div>
        
        <div class="main-content">
            <div class="battlefield">
                <div style="text-align: center; margin-bottom: 20px;">
                    <h3>🏟️ Battlefield</h3>
                    <div id="battleInfo">Generation 1 - Step 0</div>
                </div>
                <div style="text-align: center;">
                    <canvas id="war-canvas" width="700" height="500"></canvas>
                </div>
            </div>
            
            <div class="stats-panel">
                <div class="generation-info">
                    <h3>📊 War Statistics</h3>
                    <div id="generationInfo">Generation 1</div>
                </div>
                
                <div class="team-stats">
                    <div class="team-card team-blue">
                        <div class="team-name">🔵 Blue Team</div>
                        <div class="stat-row"><span>Population:</span><span id="blue-pop">0</span></div>
                        <div class="stat-row"><span>Kills:</span><span id="blue-kills">0</span></div>
                        <div class="stat-row"><span>Avg Health:</span><span id="blue-health">0</span></div>
                    </div>
                    
                    <div class="team-card team-red">
                        <div class="team-name">🔴 Red Team</div>
                        <div class="stat-row"><span>Population:</span><span id="red-pop">0</span></div>
                        <div class="stat-row"><span>Kills:</span><span id="red-kills">0</span></div>
                        <div class="stat-row"><span>Avg Health:</span><span id="red-health">0</span></div>
                    </div>
                    
                    <div class="team-card team-green">
                        <div class="team-name">🟢 Green Team</div>
                        <div class="stat-row"><span>Population:</span><span id="green-pop">0</span></div>
                        <div class="stat-row"><span>Kills:</span><span id="green-kills">0</span></div>
                        <div class="stat-row"><span>Avg Health:</span><span id="green-health">0</span></div>
                    </div>
                    
                    <div class="team-card team-yellow">
                        <div class="team-name">🟡 Yellow Team</div>
                        <div class="stat-row"><span>Population:</span><span id="yellow-pop">0</span></div>
                        <div class="stat-row"><span>Kills:</span><span id="yellow-kills">0</span></div>
                        <div class="stat-row"><span>Avg Health:</span><span id="yellow-health">0</span></div>
                    </div>
                </div>
                
                <div>
                    <h4>⚔️ Battle Log</h4>
                    <div class="battle-log" id="battleLog">
                        <div class="log-entry">War Arena initialized...</div>
                    </div>
                </div>
            </div>
        </div>
    </div>
    
    <!-- Warrior Details Modal -->
    <div class="warrior-details" id="warriorModal">
        <button class="close-btn" onclick="closeWarriorModal()">&times;</button>
        <div id="warriorContent"></div>
    </div>
    
    <script>
        // WebSocket connection
        const socket = io();
        
        // Canvas setup
        const canvas = document.getElementById('war-canvas');
        const ctx = canvas.getContext('2d');
        
        let warData = null;
        let isRunning = false;
        
        // UI Controls
        document.getElementById('startWarBtn').onclick = () => {
            socket.emit('start_war');
            isRunning = true;
            updateButtonStates();
        };
        
        document.getElementById('stopWarBtn').onclick = () => {
            socket.emit('stop_war');
            isRunning = false;
            updateButtonStates();
        };
        
        document.getElementById('evolveBtn').onclick = () => {
            socket.emit('next_generation');
        };
        
        document.getElementById('speedSlider').oninput = (e) => {
            const speed = e.target.value;
            document.getElementById('speedValue').textContent = speed + 'ms';
            socket.emit('set_speed', {speed: parseInt(speed)});
        };
        
        function updateButtonStates() {
            document.getElementById('startWarBtn').disabled = isRunning;
            document.getElementById('stopWarBtn').disabled = !isRunning;
        }
        
        // Socket event handlers
        socket.on('war_update', (data) => {
            warData = data;
            updateBattlefield();
            updateStats();
            updateBattleInfo();
        });
        
        socket.on('war_started', () => {
            isRunning = true;
            updateButtonStates();
            addBattleLog('🔥 War has begun!');
        });
        
        socket.on('war_stopped', () => {
            isRunning = false;
            updateButtonStates();
            addBattleLog('🏳️ War paused');
        });
        
        socket.on('generation_complete', (data) => {
            addBattleLog(`🏆 ${data.winner.toUpperCase().replace('_', ' ')} wins Generation ${data.generation}!`);
        });
        
        socket.on('evolution_complete', (data) => {
            addBattleLog(`🧬 Evolution complete - Generation ${data.generation}`);
        });
        
        socket.on('status', (data) => {
            addBattleLog(`ℹ️ ${data.message}`);
        });
        
        socket.on('warrior_details', (data) => {
            showWarriorDetails(data);
        });
        
        function updateBattlefield() {
            if (!warData) return;
            
            ctx.clearRect(0, 0, canvas.width, canvas.height);
            
            const envSize = warData.environment_size;
            const scaleX = canvas.width / envSize.width;
            const scaleY = canvas.height / envSize.height;
            
            // Draw territories
            drawTerritories(scaleX, scaleY);
            
            // Draw food
            drawFood(scaleX, scaleY);
            
            // Draw warriors
            drawWarriors(scaleX, scaleY);
        }
        
        function drawTerritories(scaleX, scaleY) {
            const territories = warData.territories;
            const colors = {
                'blue_team': 'rgba(78, 205, 196, 0.2)',
                'red_team': 'rgba(255, 107, 107, 0.2)',
                'green_team': 'rgba(80, 250, 123, 0.2)',
                'yellow_team': 'rgba(249, 202, 36, 0.2)'
            };
            
            for (const [team, territory] of Object.entries(territories)) {
                ctx.fillStyle = colors[team] || 'rgba(128, 128, 128, 0.2)';
                ctx.beginPath();
                ctx.arc(
                    territory.x * scaleX,
                    territory.y * scaleY,
                    territory.radius * scaleX,
                    0, 2 * Math.PI
                );
                ctx.fill();
            }
        }
        
        function drawFood(scaleX, scaleY) {
            ctx.fillStyle = '#50fa7b';
            for (let i = 0; i < warData.food.x.length; i++) {
                const x = warData.food.x[i] * scaleX;
                const y = warData.food.y[i] * scaleY;
                const size = Math.max(3, warData.food.energy_value[i] / 20);
                
                ctx.beginPath();
                ctx.arc(x, y, size, 0, 2 * Math.PI);
                ctx.fill();
            }
        }
        
        function drawWarriors(scaleX, scaleY) {
            const teamColors = {
                'blue_team': '#4ecdc4',
                'red_team': '#ff6b6b',
                'green_team': '#50fa7b',
                'yellow_team': '#f9ca24'
            };
            
            for (const [team, warriors] of Object.entries(warData.teams)) {
                ctx.fillStyle = teamColors[team] || '#888';
                ctx.strokeStyle = '#333';
                ctx.lineWidth = 2;
                
                for (let i = 0; i < warriors.x.length; i++) {
                    const x = warriors.x[i] * scaleX;
                    const y = warriors.y[i] * scaleY;
                    const health = warriors.health[i];
                    const maxHealth = 100; // Assume max health is 100
                    const size = 8 + (health / maxHealth) * 4;
                    
                    // Draw warrior
                    ctx.beginPath();
                    ctx.arc(x, y, size, 0, 2 * Math.PI);
                    ctx.fill();
                    ctx.stroke();
                    
                    // Draw health bar
                    const barWidth = 16;
                    const barHeight = 3;
                    ctx.fillStyle = 'rgba(0, 0, 0, 0.5)';
                    ctx.fillRect(x - barWidth/2, y - size - 8, barWidth, barHeight);
                    
                    ctx.fillStyle = health > 50 ? '#50fa7b' : health > 25 ? '#f9ca24' : '#ff6b6b';
                    ctx.fillRect(x - barWidth/2, y - size - 8, barWidth * (health / maxHealth), barHeight);
                    
                    // Reset fill style for next warrior
                    ctx.fillStyle = teamColors[team];
                }
            }
        }
        
        function updateStats() {
            if (!warData || !warData.stats.teams) return;
            
            const teams = warData.stats.teams;
            
            // Update team statistics
            for (const [teamKey, teamData] of Object.entries(teams)) {
                const prefix = teamKey.replace('_team', '');
                document.getElementById(`${prefix}-pop`).textContent = teamData.count || 0;
                document.getElementById(`${prefix}-kills`).textContent = teamData.total_kills || 0;
                document.getElementById(`${prefix}-health`).textContent = (teamData.avg_health || 0).toFixed(1);
            }
        }
        
        function updateBattleInfo() {
            if (!warData) return;
            
            document.getElementById('battleInfo').textContent = 
                `Generation ${warData.generation} - Step ${warData.step}`;
            document.getElementById('generationInfo').textContent = 
                `Generation ${warData.generation}`;
        }
        
        function addBattleLog(message) {
            const log = document.getElementById('battleLog');
            const entry = document.createElement('div');
            entry.className = 'log-entry';
            entry.textContent = `${new Date().toLocaleTimeString()}: ${message}`;
            log.appendChild(entry);
            log.scrollTop = log.scrollHeight;
            
            // Keep only last 20 entries
            while (log.children.length > 20) {
                log.removeChild(log.firstChild);
            }
        }
        
        // Canvas click handler for warrior inspection
        canvas.onclick = (e) => {
            if (!warData) return;
            
            const rect = canvas.getBoundingClientRect();
            const x = (e.clientX - rect.left) / (canvas.width / warData.environment_size.width);
            const y = (e.clientY - rect.top) / (canvas.height / warData.environment_size.height);
            
            // Find closest warrior
            let closestWarrior = null;
            let closestDistance = Infinity;
            
            for (const [team, warriors] of Object.entries(warData.teams)) {
                for (let i = 0; i < warriors.x.length; i++) {
                    const distance = Math.sqrt(
                        Math.pow(warriors.x[i] - x, 2) + 
                        Math.pow(warriors.y[i] - y, 2)
                    );
                    if (distance < closestDistance && distance < 20) {
                        closestDistance = distance;
                        closestWarrior = warriors.ids[i];
                    }
                }
            }
            
            if (closestWarrior) {
                socket.emit('inspect_warrior', {warrior_id: closestWarrior});
            }
        };
        
        function showWarriorDetails(warrior) {
            const modal = document.getElementById('warriorModal');
            const content = document.getElementById('warriorContent');
            
            content.innerHTML = `
                <h3>🛡️ Warrior Details</h3>
                <p><strong>ID:</strong> ${warrior.id}</p>
                <p><strong>Team:</strong> ${warrior.team.replace('_', ' ').toUpperCase()}</p>
                <p><strong>Position:</strong> (${warrior.position.x.toFixed(1)}, ${warrior.position.y.toFixed(1)})</p>
                <p><strong>Health:</strong> ${warrior.health}/${warrior.max_health}</p>
                <p><strong>Energy:</strong> ${warrior.energy}/${warrior.max_energy}</p>
                <p><strong>Age:</strong> ${warrior.age}</p>
                <p><strong>Generation:</strong> ${warrior.generation}</p>
                <p><strong>Kills:</strong> ${warrior.kills}</p>
                <p><strong>Damage:</strong> ${warrior.damage}</p>
                <p><strong>Armor:</strong> ${warrior.armor}</p>
                <p><strong>Speed:</strong> ${warrior.speed}</p>
                
                <h4>🎯 Special Traits</h4>
                ${Object.entries(warrior.special_traits).map(([trait, value]) => `
                    <div>
                        <label>${trait.charAt(0).toUpperCase() + trait.slice(1)}:</label>
                        <div class="trait-bar">
                            <div class="trait-fill" style="width: ${value * 100}%"></div>
                        </div>
                        <span>${(value * 100).toFixed(1)}%</span>
                    </div>
                `).join('')}
                
                <h4>⚔️ Combat Stats</h4>
                <p><strong>Battles Won:</strong> ${warrior.combat_stats.battles_won}</p>
                <p><strong>Battles Lost:</strong> ${warrior.combat_stats.battles_lost}</p>
                <p><strong>Damage Dealt:</strong> ${warrior.combat_stats.damage_dealt}</p>
                <p><strong>Damage Taken:</strong> ${warrior.combat_stats.damage_taken}</p>
                
                ${warrior.neural_network ? `
                    <h4>🧠 Neural Network</h4>
                    <p><strong>Fitness:</strong> ${warrior.neural_network.fitness_score.toFixed(2)}</p>
                    <p><strong>Decisions Made:</strong> ${warrior.neural_network.decisions_made}</p>
                    <p><strong>Network Size:</strong> ${warrior.neural_network.input_size} → ${warrior.neural_network.hidden_size} → ${warrior.neural_network.output_size}</p>
                ` : ''}
            `;
            
            modal.style.display = 'block';
        }
        
        function closeWarriorModal() {
            document.getElementById('warriorModal').style.display = 'none';
        }
        
        // Initialize
        updateButtonStates();
    </script>
</body>
</html>
        '''
    
    def run(self, host='localhost', port=5000, debug=False):
        """Start the web server"""
        print(f"🛡️ Starting War Simulation Web Server on http://{host}:{port}")
        print("🌐 Open your browser to view the real-time war simulation!")
        self.socketio.run(self.app, host=host, port=port, debug=debug)
