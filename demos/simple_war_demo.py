#!/usr/bin/env python3
"""
War Simulation Demo - Quick Test
================================
Simple demonstration of the 4-team war simulation with basic analysis.
"""

import sys
import os

# Add project path
project_root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "Evolutionary-Algorithm-NueralNetwork")
sys.path.insert(0, project_root)

from src.core.ecosystem import TeamType, WarEnvironment, Position
from src.neural.neural_warriors import NeuralWarrior, WarriorNeuralConfig

def simple_war_demo():
    """Run a simple war demonstration"""
    print("🛡️ Starting Simple War Demo 🛡️")
    print("-" * 40)
    
    # Create war environment
    env = WarEnvironment(200, 200)
    
    # Clear default warriors and add neural warriors
    env.warriors = []
    
    # Create 3 warriors per team for quick demo
    for team in TeamType:
        for i in range(3):
            territory = env.territories[team]
            pos = Position(territory['x'], territory['y'])
            
            warrior = NeuralWarrior(team, pos, i + 1, WarriorNeuralConfig())
            env.warriors.append(warrior)
    
    print(f"Created {len(env.warriors)} warriors across 4 teams")
    
    # Run simulation for 100 steps
    for step in range(100):
        winner = env.step()
        
        # Update fitness for all warriors
        for warrior in env.warriors:
            if warrior.is_alive:
                warrior.update_war_fitness(env)
        
        # Print status every 20 steps
        if step % 20 == 0:
            stats = env.get_war_stats()
            print(f"Step {step:3d}: ", end="")
            
            for team in TeamType:
                team_data = stats['teams'][team.value]
                color_emoji = {'blue': '🔵', 'red': '🔴', 'green': '🟢', 'yellow': '🟡'}
                emoji = color_emoji.get(team_data['color'], '⚪')
                print(f"{emoji} {team_data['count']} ", end="")
            print()
        
        if winner:
            print(f"\n🏆 {winner.value.upper()} TEAM WINS! 🏆")
            break
    
    # Final statistics
    print("\n📊 Final Statistics:")
    final_stats = env.get_war_stats()
    
    for team in TeamType:
        team_data = final_stats['teams'][team.value]
        color_emoji = {'blue': '🔵', 'red': '🔴', 'green': '🟢', 'yellow': '🟡'}
        emoji = color_emoji.get(team_data['color'], '⚪')
        
        print(f"{emoji} {team.value.upper().replace('_', ' ')}:")
        print(f"   Survivors: {team_data['count']}")
        print(f"   Total Kills: {team_data['total_kills']}")
        print(f"   Avg Health: {team_data['avg_health']:.1f}")
        print(f"   Avg Energy: {team_data['avg_energy']:.1f}")
    
    print("\n✨ Demo Complete! ✨")

if __name__ == "__main__":
    simple_war_demo()
