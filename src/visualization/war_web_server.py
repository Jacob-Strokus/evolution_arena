#!/usr/bin/env python3
"""
War Simulation Web Server - Enhanced Visual Style
Real-time web interface for the 4-team evolution war simulation
Matching the visual style of the original ecosystem project
"""

from flask import Flask, render_template_string
from flask_socketio import SocketIO, emit
import json
import time
import threading

class WarSimulationWebServer:
    """Enhanced web server for war simulation visualization"""
    
    def __init__(self, war_simulation):
        self.app = Flask(__name__)
        self.app.config['SECRET_KEY'] = 'war_simulation_key'
        
        # Enhanced SocketIO setup
        self.socketio = SocketIO(self.app, cors_allowed_origins="*")
        
        self.war_simulation = war_simulation
        self.running = False
        self.simulation_speed = 100  # milliseconds between updates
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
                emit('status', {'message': 'War simulation already running'})
        
        @self.socketio.on('stop_war')
        def handle_stop():
            print('🏳️ Stopping war simulation...')
            self.running = False
            emit('war_stopped', {'status': 'stopped'})
        
        @self.socketio.on('set_speed')
        def handle_speed_change(data):
            self.simulation_speed = max(10, min(1000, data.get('speed', 100)))
            print(f'⚡ Speed set to {self.simulation_speed}ms')
            emit('status', {'message': f'Speed set to {self.simulation_speed}ms'})
        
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
            'generation': self.war_simulation.generation,
            'total_warriors': len([w for w in env.warriors if w.is_alive]),
            'blue_team': teams_data['blue_team'],
            'red_team': teams_data['red_team'],
            'green_team': teams_data['green_team'],
            'yellow_team': teams_data['yellow_team'],
            'food': food_data,
            'territories': territories_data,
            'teams': war_stats.get('teams', {}),
            'battle_log': self.battle_log[-10:]  # Last 10 events
        }
    
    def get_empty_war_data(self):
        """Return empty war data structure"""
        return {
            'step': 0,
            'generation': 1,
            'total_warriors': 0,
            'blue_team': {'x': [], 'y': [], 'health': [], 'energy': [], 'ids': [], 'kills': [], 'traits': []},
            'red_team': {'x': [], 'y': [], 'health': [], 'energy': [], 'ids': [], 'kills': [], 'traits': []},
            'green_team': {'x': [], 'y': [], 'health': [], 'energy': [], 'ids': [], 'kills': [], 'traits': []},
            'yellow_team': {'x': [], 'y': [], 'health': [], 'energy': [], 'ids': [], 'kills': [], 'traits': []},
            'food': {'x': [], 'y': [], 'energy_value': []},
            'territories': {},
            'teams': {},
            'battle_log': []
        }
    
    def get_warrior_details(self, warrior_id):
        """Get detailed information about a specific warrior"""
        if not hasattr(self.war_simulation, 'environment') or not self.war_simulation.environment:
            return None
        
        # Find the warrior by ID
        target_warrior = None
        for warrior in self.war_simulation.environment.warriors:
            if warrior.id == warrior_id and warrior.is_alive:
                target_warrior = warrior
                break
        
        if not target_warrior:
            return None
        
        # Extract warrior information
        warrior_details = {
            'id': target_warrior.id,
            'team': target_warrior.team_type.value,
            'health': target_warrior.health,
            'energy': target_warrior.energy,
            'age': target_warrior.age,
            'kills': target_warrior.kills,
            'damage': target_warrior.damage,
            'armor': target_warrior.armor,
            'battles_won': target_warrior.battles_won,
            'battles_lost': target_warrior.battles_lost,
            'damage_dealt': target_warrior.damage_dealt,
            'damage_taken': target_warrior.damage_taken,
            'traits': target_warrior.special_traits,
            'position': {'x': target_warrior.position.x, 'y': target_warrior.position.y}
        }
        
        return warrior_details
    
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
                    
                    # Wait before next update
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
    <title>🛡️ Evolution Arena - War Simulation</title>
    <script src="https://cdnjs.cloudflare.com/ajax/libs/socket.io/4.0.1/socket.io.js"></script>
    <script src="https://cdnjs.cloudflare.com/ajax/libs/d3/7.0.0/d3.min.js"></script>
    <style>
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            margin: 0;
            padding: 20px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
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
        }
        
        button {
            background: linear-gradient(45deg, #4CAF50, #45a049);
            color: white;
            border: none;
            padding: 12px 24px;
            border-radius: 25px;
            cursor: pointer;
            font-size: 16px;
            font-weight: bold;
            transition: all 0.3s ease;
            box-shadow: 0 4px 15px rgba(0, 0, 0, 0.2);
        }
        
        button:hover {
            transform: translateY(-2px);
            box-shadow: 0 6px 20px rgba(0, 0, 0, 0.3);
        }
        
        button:disabled {
            background: #666;
            cursor: not-allowed;
            transform: none;
        }
        
        #stopBtn {
            background: linear-gradient(45deg, #f44336, #d32f2f);
        }
        
        #evolveBtn {
            background: linear-gradient(45deg, #9C27B0, #7B1FA2);
        }
        
        .speed-control {
            display: flex;
            align-items: center;
            gap: 10px;
        }
        
        input[type="range"] {
            width: 150px;
        }
        
        .simulation-area {
            background: rgba(255, 255, 255, 0.95);
            border-radius: 15px;
            padding: 20px;
            color: #333;
            box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);
        }
        
        .canvas-container {
            text-align: center;
            margin-bottom: 20px;
        }
        
        #war-canvas {
            border: 2px solid #ddd;
            border-radius: 10px;
            background: #f9f9f9;
            max-width: 100%;
            height: auto;
            cursor: pointer;
        }
        
        .team-stats {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 15px;
            margin-top: 20px;
        }
        
        .team-card {
            padding: 15px;
            border-radius: 10px;
            text-align: center;
            color: white;
            font-weight: bold;
        }
        
        .team-blue { background: linear-gradient(135deg, #2196F3, #1976D2); }
        .team-red { background: linear-gradient(135deg, #f44336, #d32f2f); }
        .team-green { background: linear-gradient(135deg, #4CAF50, #388E3C); }
        .team-yellow { background: linear-gradient(135deg, #FF9800, #F57C00); }
        
        .team-value {
            font-size: 24px;
            font-weight: bold;
            margin-bottom: 5px;
        }
        
        .team-label {
            font-size: 14px;
            opacity: 0.9;
        }
        
        .war-stats {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 15px;
            margin-top: 20px;
        }
        
        .stat-card {
            background: linear-gradient(135deg, #667eea, #764ba2);
            color: white;
            padding: 15px;
            border-radius: 10px;
            text-align: center;
        }
        
        .stat-value {
            font-size: 24px;
            font-weight: bold;
            margin-bottom: 5px;
        }
        
        .stat-label {
            font-size: 14px;
            opacity: 0.9;
        }
        
        .connection-status {
            position: fixed;
            top: 20px;
            right: 20px;
            padding: 10px 15px;
            border-radius: 20px;
            font-weight: bold;
            font-size: 14px;
        }
        
        .connected {
            background: #4CAF50;
            color: white;
        }
        
        .disconnected {
            background: #f44336;
            color: white;
        }
        
        /* Modal Styles for Warrior Inspection */
        .modal {
            display: none;
            position: fixed;
            z-index: 1000;
            left: 0;
            top: 0;
            width: 100%;
            height: 100%;
            background-color: rgba(0,0,0,0.8);
            animation: fadeIn 0.3s ease-in-out;
        }
        
        .modal-content {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            margin: 5% auto;
            padding: 0;
            border-radius: 15px;
            width: 90%;
            max-width: 800px;
            max-height: 80vh;
            overflow-y: auto;
            box-shadow: 0 20px 60px rgba(0, 0, 0, 0.5);
            color: white;
        }
        
        .modal-header {
            padding: 20px;
            border-bottom: 1px solid rgba(255,255,255,0.2);
            display: flex;
            justify-content: space-between;
            align-items: center;
        }
        
        .modal-body {
            padding: 20px;
        }
        
        .close {
            color: white;
            font-size: 28px;
            font-weight: bold;
            cursor: pointer;
            transition: color 0.3s;
        }
        
        .close:hover {
            color: #ff6b6b;
        }
        
        .info-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
            gap: 20px;
            margin-bottom: 20px;
        }
        
        .info-card {
            background: rgba(255, 255, 255, 0.1);
            padding: 15px;
            border-radius: 10px;
            backdrop-filter: blur(10px);
        }
        
        .traits-container {
            background: rgba(255, 255, 255, 0.1);
            padding: 15px;
            border-radius: 10px;
            margin-top: 15px;
        }
        
        .trait-bar {
            display: flex;
            align-items: center;
            margin-bottom: 10px;
        }
        
        .trait-label {
            width: 120px;
            font-weight: bold;
        }
        
        .trait-progress {
            flex: 1;
            height: 20px;
            background: rgba(255,255,255,0.2);
            border-radius: 10px;
            overflow: hidden;
            margin: 0 10px;
        }
        
        .trait-fill {
            height: 100%;
            background: linear-gradient(90deg, #4CAF50, #2196F3);
            transition: width 0.3s ease;
        }
        
        .trait-value {
            width: 50px;
            text-align: right;
        }
        
        @keyframes fadeIn {
            from { opacity: 0; }
            to { opacity: 1; }
        }
        
        @keyframes highlight {
            0% { background-color: rgba(255, 255, 0, 0.3); }
            100% { background-color: transparent; }
        }
        
        .highlight {
            animation: highlight 0.8s ease-in-out;
        }
        
        .log {
            background: rgba(0, 0, 0, 0.7);
            color: #00ff00;
            padding: 15px;
            border-radius: 10px;
            margin-top: 20px;
            max-height: 200px;
            overflow-y: auto;
            font-family: 'Courier New', monospace;
            font-size: 12px;
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🛡️ Evolution Arena - War Simulation</h1>
            <p>Watch 4 teams evolve and battle in real-time!</p>
        </div>
        
        <div class="controls">
            <button id="startBtn" onclick="startWar()">🔥 Start War</button>
            <button id="stopBtn" onclick="stopWar()" disabled>⏹️ Stop War</button>
            <button id="evolveBtn" onclick="evolveGeneration()">🧬 Evolve Generation</button>
            
            <div class="speed-control">
                <label for="speedSlider">Speed:</label>
                <input type="range" id="speedSlider" min="10" max="500" value="100" onchange="changeSpeed(this.value)">
                <span id="speedValue">100ms</span>
            </div>
        </div>
        
        <div class="simulation-area">
            <div class="canvas-container">
                <canvas id="war-canvas" width="800" height="600"></canvas>
            </div>
            
            <div class="team-stats" id="teamStats">
                <!-- Team statistics will be populated here -->
            </div>
            
            <div class="war-stats" id="warStats">
                <!-- War statistics will be populated here -->
            </div>
        </div>
        
        <div class="log" id="log"></div>
    </div>
    
    <div id="connection-status" class="connection-status disconnected">Disconnected</div>
    
    <!-- Warrior Details Modal -->
    <div id="warriorModal" class="modal">
        <div class="modal-content">
            <div class="modal-header">
                <h2>🛡️ Warrior Details</h2>
                <span class="close">&times;</span>
            </div>
            <div class="modal-body">
                <div class="info-grid">
                    <div class="info-card">
                        <h3>Basic Information</h3>
                        <p><strong>ID:</strong> <span id="warrior-id">-</span></p>
                        <p><strong>Team:</strong> <span id="warrior-team">-</span></p>
                        <p><strong>Health:</strong> <span id="warrior-health">-</span></p>
                        <p><strong>Energy:</strong> <span id="warrior-energy">-</span></p>
                        <p><strong>Age:</strong> <span id="warrior-age">-</span> steps</p>
                    </div>
                    
                    <div class="info-card">
                        <h3>Combat Stats</h3>
                        <p><strong>Kills:</strong> <span id="warrior-kills">-</span></p>
                        <p><strong>Damage:</strong> <span id="warrior-damage">-</span></p>
                        <p><strong>Armor:</strong> <span id="warrior-armor">-</span></p>
                        <p><strong>Battles Won:</strong> <span id="warrior-battles-won">-</span></p>
                        <p><strong>Battles Lost:</strong> <span id="warrior-battles-lost">-</span></p>
                    </div>
                </div>
                
                <div class="traits-container">
                    <h3>🧬 Evolutionary Traits</h3>
                    <div id="traits-display"></div>
                </div>
            </div>
        </div>
    </div>

    <script>
        // WebSocket connection
        const socket = io();
        let isConnected = false;
        let currentWarriorData = null;
        
        // UI elements
        const canvas = document.getElementById('war-canvas');
        const ctx = canvas.getContext('2d');
        const startBtn = document.getElementById('startBtn');
        const stopBtn = document.getElementById('stopBtn');
        const evolveBtn = document.getElementById('evolveBtn');
        const speedSlider = document.getElementById('speedSlider');
        const speedValue = document.getElementById('speedValue');
        const connectionStatus = document.getElementById('connection-status');
        const log = document.getElementById('log');
        const modal = document.getElementById('warriorModal');
        const closeModal = document.getElementsByClassName('close')[0];
        
        // Socket events
        socket.on('connect', function() {
            isConnected = true;
            updateConnectionStatus(true);
            addLog('✅ Connected to War Arena');
        });
        
        socket.on('disconnect', function() {
            isConnected = false;
            updateConnectionStatus(false);
            addLog('❌ Disconnected from War Arena');
        });
        
        socket.on('war_update', function(data) {
            drawWarBattlefield(data);
            updateTeamStats(data.teams);
            updateWarStats(data);
            
            // Update warrior inspector if open
            if (modal.style.display === 'block' && currentWarriorData) {
                socket.emit('inspect_warrior', { warrior_id: currentWarriorData.id });
            }
        });
        
        socket.on('war_started', function(data) {
            addLog('🔥 War simulation started!');
            startBtn.disabled = true;
            stopBtn.disabled = false;
        });
        
        socket.on('war_stopped', function(data) {
            addLog('⏹️ War simulation stopped');
            startBtn.disabled = false;
            stopBtn.disabled = true;
        });
        
        socket.on('evolution_complete', function(data) {
            addLog('🧬 Evolution to generation ' + data.generation + ' complete!');
        });
        
        socket.on('status', function(data) {
            addLog('ℹ️ ' + data.message);
        });
        
        socket.on('warrior_details', function(data) {
            showWarriorModal(data);
        });
        
        socket.on('warrior_not_found', function(data) {
            addLog('⚠️ Warrior ' + data.warrior_id + ' no longer exists');
            modal.style.display = 'none';
        });
        
        // Button functions
        function startWar() {
            socket.emit('start_war');
        }
        
        function stopWar() {
            socket.emit('stop_war');
        }
        
        function evolveGeneration() {
            socket.emit('next_generation');
        }
        
        function changeSpeed(value) {
            socket.emit('set_speed', { speed: parseInt(value) });
            speedValue.textContent = value + 'ms';
        }
        
        // Canvas click handler for warrior inspection
        canvas.addEventListener('click', function(event) {
            const rect = canvas.getBoundingClientRect();
            const canvasX = event.clientX - rect.left;
            const canvasY = event.clientY - rect.top;
            
            // Convert canvas coordinates to simulation coordinates
            const scaleX = canvas.width / 300;  // Assuming 300x300 war environment
            const scaleY = canvas.height / 300;
            const simX = canvasX / scaleX;
            const simY = canvasY / scaleY;
            
            const warrior = findWarriorAtPosition(simX, simY);
            if (warrior) {
                socket.emit('inspect_warrior', { warrior_id: warrior.id });
            }
        });
        
        // Modal close handlers
        closeModal.onclick = function() {
            modal.style.display = 'none';
        }
        
        window.onclick = function(event) {
            if (event.target === modal) {
                modal.style.display = 'none';
            }
        }
        
        // Drawing functions
        function drawWarBattlefield(data) {
            // Clear canvas
            ctx.clearRect(0, 0, canvas.width, canvas.height);
            
            // Store current data for click detection
            window.currentWarData = data;
            
            const scaleX = canvas.width / 300;  // War environment is 300x300
            const scaleY = canvas.height / 300;
            
            // Draw food sources
            if (data.food) {
                ctx.fillStyle = '#FFA726';
                for (let i = 0; i < data.food.x.length; i++) {
                    const x = data.food.x[i] * scaleX;
                    const y = data.food.y[i] * scaleY;
                    ctx.beginPath();
                    ctx.arc(x, y, 3, 0, 2 * Math.PI);
                    ctx.fill();
                }
            }
            
            // Draw team territories (spawn zones)
            if (data.territories) {
                ctx.strokeStyle = 'rgba(100, 100, 100, 0.3)';
                ctx.lineWidth = 2;
                
                const territoryColors = {
                    'blue_team': 'rgba(33, 150, 243, 0.1)',
                    'red_team': 'rgba(244, 67, 54, 0.1)',
                    'green_team': 'rgba(76, 175, 80, 0.1)',
                    'yellow_team': 'rgba(255, 152, 0, 0.1)'
                };
                
                for (const [team, territory] of Object.entries(data.territories)) {
                    const x = territory.x * scaleX;
                    const y = territory.y * scaleY;
                    const radius = territory.radius * scaleX;
                    
                    ctx.fillStyle = territoryColors[team] || 'rgba(128, 128, 128, 0.1)';
                    ctx.beginPath();
                    ctx.arc(x, y, radius, 0, 2 * Math.PI);
                    ctx.fill();
                    ctx.stroke();
                }
            }
            
            // Draw warriors by team
            drawTeamWarriors(data.blue_team, '#2196F3', scaleX, scaleY, 'square');
            drawTeamWarriors(data.red_team, '#f44336', scaleX, scaleY, 'triangle');
            drawTeamWarriors(data.green_team, '#4CAF50', scaleX, scaleY, 'circle');
            drawTeamWarriors(data.yellow_team, '#FF9800', scaleX, scaleY, 'diamond');
        }
        
        function drawTeamWarriors(teamData, color, scaleX, scaleY, shape) {
            if (!teamData || !teamData.x) return;
            
            ctx.fillStyle = color;
            ctx.strokeStyle = 'rgba(0, 0, 0, 0.3)';
            ctx.lineWidth = 1;
            
            for (let i = 0; i < teamData.x.length; i++) {
                const x = teamData.x[i] * scaleX;
                const y = teamData.y[i] * scaleY;
                const health = teamData.health ? teamData.health[i] : 100;
                const size = 4 + (health / 100) * 3; // Size based on health
                
                ctx.beginPath();
                
                switch (shape) {
                    case 'square': // Blue team
                        ctx.rect(x - size, y - size, size * 2, size * 2);
                        break;
                    case 'triangle': // Red team
                        ctx.moveTo(x, y - size);
                        ctx.lineTo(x - size, y + size);
                        ctx.lineTo(x + size, y + size);
                        ctx.closePath();
                        break;
                    case 'circle': // Green team
                        ctx.arc(x, y, size, 0, 2 * Math.PI);
                        break;
                    case 'diamond': // Yellow team
                        ctx.moveTo(x, y - size);
                        ctx.lineTo(x + size, y);
                        ctx.lineTo(x, y + size);
                        ctx.lineTo(x - size, y);
                        ctx.closePath();
                        break;
                }
                
                ctx.fill();
                ctx.stroke();
            }
        }
        
        function findWarriorAtPosition(simX, simY) {
            if (!window.currentWarData) return null;
            
            const tolerance = 8; // Click tolerance
            const teams = ['blue_team', 'red_team', 'green_team', 'yellow_team'];
            
            for (const teamName of teams) {
                const teamData = window.currentWarData[teamName];
                if (!teamData || !teamData.x) continue;
                
                for (let i = 0; i < teamData.x.length; i++) {
                    const dx = teamData.x[i] - simX;
                    const dy = teamData.y[i] - simY;
                    if (Math.sqrt(dx * dx + dy * dy) < tolerance) {
                        return {
                            id: teamData.ids[i],
                            team: teamName
                        };
                    }
                }
            }
            
            return null;
        }
        
        function updateTeamStats(teamsData) {
            const container = document.getElementById('teamStats');
            if (!teamsData) return;
            
            container.innerHTML = '';
            
            const teamInfo = {
                'blue_team': { name: '🔵 Blue Team', speciality: 'Speed & Agility', class: 'team-blue' },
                'red_team': { name: '🔴 Red Team', speciality: 'Combat & Strength', class: 'team-red' },
                'green_team': { name: '🟢 Green Team', speciality: 'Intelligence', class: 'team-green' },
                'yellow_team': { name: '🟡 Yellow Team', speciality: 'Endurance', class: 'team-yellow' }
            };
            
            for (const [teamKey, teamData] of Object.entries(teamsData)) {
                const info = teamInfo[teamKey];
                if (!info) continue;
                
                const card = document.createElement('div');
                card.className = `team-card ${info.class}`;
                card.innerHTML = `
                    <div class="team-value">${teamData.count || 0}</div>
                    <div class="team-label">${info.name}</div>
                    <div class="team-label">${info.speciality}</div>
                    <div class="team-label">Kills: ${teamData.total_kills || 0}</div>
                `;
                container.appendChild(card);
            }
        }
        
        function updateWarStats(data) {
            const container = document.getElementById('warStats');
            container.innerHTML = `
                <div class="stat-card">
                    <div class="stat-value">${data.step || 0}</div>
                    <div class="stat-label">Time Steps</div>
                </div>
                <div class="stat-card">
                    <div class="stat-value">${data.generation || 1}</div>
                    <div class="stat-label">Generation</div>
                </div>
                <div class="stat-card">
                    <div class="stat-value">${data.total_warriors || 0}</div>
                    <div class="stat-label">Total Warriors</div>
                </div>
                <div class="stat-card">
                    <div class="stat-value">${(data.food ? data.food.x.length : 0)}</div>
                    <div class="stat-label">Food Sources</div>
                </div>
            `;
        }
        
        function showWarriorModal(warriorData) {
            currentWarriorData = warriorData;
            updateWarriorModalContent(warriorData);
            modal.style.display = 'block';
        }
        
        function updateWarriorModalContent(warriorData) {
            // Update basic info
            updateFieldWithHighlight('warrior-id', warriorData.id);
            updateFieldWithHighlight('warrior-team', warriorData.team || 'Unknown');
            updateFieldWithHighlight('warrior-health', (warriorData.health || 0).toFixed(1));
            updateFieldWithHighlight('warrior-energy', (warriorData.energy || 0).toFixed(1));
            updateFieldWithHighlight('warrior-age', warriorData.age || 0);
            updateFieldWithHighlight('warrior-kills', warriorData.kills || 0);
            updateFieldWithHighlight('warrior-damage', warriorData.damage || 0);
            updateFieldWithHighlight('warrior-armor', warriorData.armor || 0);
            updateFieldWithHighlight('warrior-battles-won', warriorData.battles_won || 0);
            updateFieldWithHighlight('warrior-battles-lost', warriorData.battles_lost || 0);
            
            // Update traits
            if (warriorData.traits) {
                const traitsContainer = document.getElementById('traits-display');
                traitsContainer.innerHTML = '';
                
                for (const [traitName, value] of Object.entries(warriorData.traits)) {
                    const traitDiv = document.createElement('div');
                    traitDiv.className = 'trait-bar';
                    traitDiv.innerHTML = `
                        <div class="trait-label">${traitName.charAt(0).toUpperCase() + traitName.slice(1)}:</div>
                        <div class="trait-progress">
                            <div class="trait-fill" style="width: ${(value * 100).toFixed(1)}%"></div>
                        </div>
                        <div class="trait-value">${(value * 100).toFixed(1)}%</div>
                    `;
                    traitsContainer.appendChild(traitDiv);
                }
            }
        }
        
        function updateFieldWithHighlight(fieldId, value) {
            const element = document.getElementById(fieldId);
            if (element && element.textContent !== value.toString()) {
                element.textContent = value;
                element.classList.add('highlight');
                setTimeout(() => element.classList.remove('highlight'), 800);
            }
        }
        
        function updateConnectionStatus(connected) {
            if (connected) {
                connectionStatus.textContent = 'Connected';
                connectionStatus.className = 'connection-status connected';
            } else {
                connectionStatus.textContent = 'Disconnected';
                connectionStatus.className = 'connection-status disconnected';
            }
        }
        
        function addLog(message) {
            const log = document.getElementById('log');
            const now = new Date();
            const timestamp = now.toLocaleTimeString();
            log.innerHTML += `<div>[${timestamp}] ${message}</div>`;
            log.scrollTop = log.scrollHeight;
            
            // Limit log entries
            const lines = log.querySelectorAll('div');
            if (lines.length > 50) {
                lines[0].remove();
            }
        }
        
        // Initialize canvas size
        function resizeCanvas() {
            const container = canvas.parentElement;
            const maxWidth = container.clientWidth - 40;
            const aspectRatio = 300 / 300; // War environment aspect ratio
            
            if (maxWidth < 800) {
                canvas.style.width = maxWidth + 'px';
                canvas.style.height = (maxWidth / aspectRatio) + 'px';
            }
        }
        
        window.addEventListener('resize', resizeCanvas);
        resizeCanvas();
    </script>
</body>
</html>
        '''
    
    def run(self, host='localhost', port=5000, debug=False):
        """Start the web server"""
        print(f"🛡️ Starting War Simulation Web Server on http://{host}:{port}")
        print("🌐 Open your browser to view the real-time war simulation!")
        self.socketio.run(self.app, host=host, port=port, debug=debug)

if __name__ == '__main__':
    from war_simulation import WarSimulation, WarSimulationConfig
    
    # Create war simulation
    config = WarSimulationConfig()
    war_sim = WarSimulation(config)
    
    # Create and run web server
    server = WarSimulationWebServer(war_sim)
    server.run()
