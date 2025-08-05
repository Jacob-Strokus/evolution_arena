#!/usr/bin/env python3
"""
Main script for 4-Team Evolutionary War Simulation with Neural Networks
Real-time web visualization of team-based combat evolution

This script provides the main entry point for running the war simulation
with 4 teams of neural network-enabled warriors that evolve combat strategies.
"""

import os
import sys
import logging
from typing import Optional

# Add the src directory to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from war_simulation import WarSimulation, WarSimulationConfig
from src.visualization.war_web_server import WarSimulationWebServer

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class EvolutionArena:
    """Main controller for the 4-team war simulation"""
    
    def __init__(self, config: Optional[dict] = None):
        """Initialize the evolution arena"""
        self.config = config or self.get_default_config()
        
        # Create war simulation config
        war_config = WarSimulationConfig()
        war_config.environment_width = self.config['environment']['width']
        war_config.environment_height = self.config['environment']['height']
        war_config.initial_warriors_per_team = self.config['population']['warriors_per_team']
        war_config.mutation_rate = self.config['evolution']['mutation_rate']
        war_config.generation_length = self.config['simulation']['steps_per_generation']
        war_config.max_generations = self.config['simulation']['max_generations']
        
        # Create war simulation
        self.war_simulation = WarSimulation(war_config)
        
        logger.info("🛡️ Evolution Arena initialized - 4-Team War Simulation ready!")
    
    def get_default_config(self) -> dict:
        """Get default configuration for the war simulation"""
        return {
            'environment': {
                'width': 400,
                'height': 400,
                'food_sources': 30
            },
            'population': {
                'warriors_per_team': 15  # 15 warriors per team = 60 total
            },
            'evolution': {
                'mutation_rate': 0.15,
                'crossover_rate': 0.8,
                'elite_percentage': 0.25
            },
            'neural': {
                'input_size': 15,  # Enhanced for war sensors
                'hidden_size': 12,
                'output_size': 6,  # Move, attack, defend actions
                'activation_function': 'relu'
            },
            'simulation': {
                'steps_per_generation': 2000,
                'max_generations': 50
            }
        }
    
    def run_console_mode(self, generations: int = 10):
        """Run war simulation in console mode"""
        logger.info(f"⚔️ Starting console war simulation: {generations} generations")
        
        for generation in range(generations):
            logger.info(f"\n=== 🏟️ Generation {generation + 1}/{generations} ===")
            
            # Run war generation (no steps parameter needed)
            winner = self.war_simulation.run_generation()
            
            # Print generation results
            if winner:
                logger.info(f"🏆 {winner.value.upper().replace('_', ' ')} wins Generation {generation + 1}!")
            
            # Print statistics
            stats = self.war_simulation.get_current_stats()
            print(f"\n📊 Generation {generation + 1} Results:")
            for team, team_stats in stats['teams'].items():
                print(f"  {team.replace('_', ' ').title()}: {team_stats['count']} warriors, {team_stats['total_kills']} kills")
            
            # Evolve population (except on last generation)
            if generation < generations - 1:
                self.war_simulation.evolve_population()
                logger.info("🧬 Population evolved for next generation")
        
        logger.info("⚔️ War simulation complete!")
        return self.war_simulation.statistics
    
    def start_web_server(self, host='localhost', port=5000):
        """Start the web visualization server for real-time war display"""
        logger.info("🌐 Starting War Arena Web Server...")
        
        web_server = WarSimulationWebServer(self.war_simulation)
        
        print(f"""
╔═══════════════════════════════════════════════════════════╗
║                    🛡️ EVOLUTION ARENA ⚔️                    ║
║                                                           ║
║  🌐 Web Server: http://{host}:{port}                      ║
║  🎮 Open your browser to view the real-time war!         ║
║                                                           ║
║  Teams:                                                   ║
║  🔵 Blue Team  - Defensive Specialists                   ║
║  🔴 Red Team   - Aggressive Raiders                      ║
║  🟢 Green Team - Strategic Hunters                       ║
║  🟡 Yellow Team - Endurance Masters                      ║
║                                                           ║
║  Features:                                                ║
║  • Real-time battlefield visualization                   ║
║  • Click warriors to inspect details                     ║
║  • Team statistics and evolution tracking                ║
║  • Battle log with war events                            ║
║  • Adjustable simulation speed                           ║
║                                                           ║
║  Controls:                                                ║
║  🔥 Start War - Begin the battle simulation              ║
║  🏳️ Stop War  - Pause the simulation                     ║
║  🧬 Evolve    - Trigger next generation                  ║
║                                                           ║
╚═══════════════════════════════════════════════════════════╝
        """)
        
        try:
            web_server.run(host=host, port=port, debug=False)
        except KeyboardInterrupt:
            logger.info("🏳️ War Arena shut down by user")
        except Exception as e:
            logger.error(f"❌ Web server error: {e}")
            raise
    
    def quick_battle_demo(self):
        """Run a quick demonstration battle"""
        logger.info("🚀 Starting Quick Battle Demo...")
        
        # Set a shorter generation length for the demo
        original_length = self.war_simulation.config.generation_length
        self.war_simulation.config.generation_length = 500  # Shorter for demo
        
        # Run a short battle
        winner = self.war_simulation.run_generation()
        
        # Restore original length
        self.war_simulation.config.generation_length = original_length
        
        # Show results
        stats = self.war_simulation.get_current_stats()
        print("\n🏟️ Quick Battle Results:")
        print("=" * 50)
        
        for team, team_stats in stats['teams'].items():
            team_name = team.replace('_', ' ').title()
            print(f"{team_name:15} | Warriors: {team_stats['count']:3} | Kills: {team_stats['total_kills']:3} | Avg Health: {team_stats['avg_health']:.1f}")
        
        if winner:
            print(f"\n🏆 {winner.value.upper().replace('_', ' ')} dominates the battlefield!")
        else:
            print("\n⚔️ Battle continues - no clear victor yet!")
        
        print("\n💡 Tip: Run with --web to see the full real-time visualization!")

def main():
    """Main function - Entry point for Evolution Arena"""
    logger.info("🛡️ Starting Evolution Arena - 4-Team Neural War Simulation")
    
    try:
        # Create arena
        arena = EvolutionArena()
        
        # Parse command line arguments
        if len(sys.argv) > 1:
            if sys.argv[1] == '--console':
                # Console mode: Run multiple generations
                generations = int(sys.argv[2]) if len(sys.argv) > 2 else 10
                stats = arena.run_console_mode(generations=generations)
                print("\n=== 📊 Final War Statistics ===")
                stats.print_summary()
            
            elif sys.argv[1] == '--demo':
                # Quick demo mode
                arena.quick_battle_demo()
            
            elif sys.argv[1] == '--help':
                print("""
🛡️ Evolution Arena - 4-Team War Simulation

Usage:
  python main.py                    Start web server (default)
  python main.py --web              Start web visualization server  
  python main.py --console [N]      Run N generations in console (default: 10)
  python main.py --demo             Quick battle demonstration
  python main.py --help             Show this help message

Examples:
  python main.py                    # Web mode - open http://localhost:5000
  python main.py --console 20       # Run 20 generations in console
  python main.py --demo             # Quick 500-step battle demo
                """)
                return
            
            else:
                # Default: Web server mode
                arena.start_web_server()
        
        else:
            # Default: Web server mode for interactive visualization
            arena.start_web_server()
    
    except KeyboardInterrupt:
        logger.info("🏳️ Evolution Arena interrupted by user")
    except Exception as e:
        logger.error(f"❌ Arena error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
