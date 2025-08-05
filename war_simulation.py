#!/usr/bin/env python3
"""
Multi-Team War Evolution Simulation
===================================

Four-team evolutionary algorithm war simulation where Blue, Red, Green, and Yellow teams
battle for supremacy while evolving unique traits and abilities.

Team Specializations:
- Blue Team: Speed & Agility (enhanced movement, evasion, hit-and-run tactics)
- Red Team: Strength & Combat (damage, armor, direct confrontation)
- Green Team: Intelligence & Strategy (neural complexity, cooperation, tactics)
- Yellow Team: Endurance & Resources (energy efficiency, reproduction, sustainability)

Usage:
    python war_simulation.py              # Run basic war simulation
    python war_simulation.py --generations 100   # Extended evolution
    python war_simulation.py --web        # Web interface (coming soon)
    python war_simulation.py --analysis   # Detailed performance analysis
"""

import sys
import os
import argparse
import random
import math
import time
import numpy as np
from typing import List, Dict, Any, Optional

# Add project root to Python path
project_root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "Evolutionary-Algorithm-NueralNetwork")
sys.path.insert(0, project_root)

from src.core.ecosystem import TeamType, WarEnvironment, Position
from src.neural.neural_warriors import NeuralWarrior, WarriorNeuralConfig
from src.evolution.genetic_evolution import GeneticAlgorithm, EvolutionConfig

class WarSimulationConfig:
    """Configuration for war simulation"""
    def __init__(self):
        self.environment_width = 400
        self.environment_height = 400
        self.initial_warriors_per_team = 10
        self.max_simulation_steps = 2000
        self.generation_length = 1500
        self.max_generations = 50
        self.mutation_rate = 0.25
        self.enable_neural_evolution = True
        self.enable_trait_evolution = True
        self.show_visualization = True
        self.analysis_interval = 100

class WarStatistics:
    """Track comprehensive war statistics"""
    def __init__(self):
        self.generation_stats = []
        self.team_performance = {team: [] for team in TeamType}
        self.evolution_history = []
        self.battle_log = []
        
    def record_generation(self, generation: int, environment: WarEnvironment, 
                         warriors: List[NeuralWarrior]):
        """Record statistics for a generation"""
        stats = {
            'generation': generation,
            'timestamp': time.time(),
            'team_counts': {},
            'team_performance': {},
            'evolution_metrics': {}
        }
        
        for team in TeamType:
            team_warriors = [w for w in warriors if w.team_type == team and w.is_alive]
            
            if team_warriors:
                stats['team_counts'][team.value] = len(team_warriors)
                stats['team_performance'][team.value] = {
                    'avg_kills': sum(w.kills for w in team_warriors) / len(team_warriors),
                    'avg_health': sum(w.health for w in team_warriors) / len(team_warriors),
                    'avg_energy': sum(w.energy for w in team_warriors) / len(team_warriors),
                    'avg_fitness': sum(w.brain.fitness_score for w in team_warriors) / len(team_warriors),
                    'total_damage_dealt': sum(w.damage_dealt for w in team_warriors),
                    'avg_generation': sum(w.generation for w in team_warriors) / len(team_warriors),
                    'trait_averages': self._calculate_trait_averages(team_warriors)
                }
            else:
                stats['team_counts'][team.value] = 0
                stats['team_performance'][team.value] = {
                    'avg_kills': 0, 'avg_health': 0, 'avg_energy': 0,
                    'avg_fitness': 0, 'total_damage_dealt': 0,
                    'avg_generation': 0, 'trait_averages': {}
                }
        
        self.generation_stats.append(stats)
        return stats
    
    def _calculate_trait_averages(self, warriors: List[NeuralWarrior]) -> Dict[str, float]:
        """Calculate average trait values for a group of warriors"""
        if not warriors:
            return {}
        
        trait_sums = {}
        for warrior in warriors:
            for trait, value in warrior.special_traits.items():
                trait_sums[trait] = trait_sums.get(trait, 0) + value
        
        return {trait: total / len(warriors) for trait, total in trait_sums.items()}

class WarSimulation:
    """Main war simulation orchestrator"""
    
    def __init__(self, config: WarSimulationConfig):
        self.config = config
        self.statistics = WarStatistics()
        self.generation = 0
        self.environment = None
        self.warriors = []
        
        # Evolution setup
        evolution_config = EvolutionConfig(
            generation_length=config.generation_length,
            max_generations=config.max_generations,
            mutation_rate=config.mutation_rate,
            population_size=config.initial_warriors_per_team * 4
        )
        self.genetic_algorithm = GeneticAlgorithm(evolution_config)
        
        print("🛡️  WAR SIMULATION INITIALIZED 🛡️")
        print(f"Environment: {config.environment_width}x{config.environment_height}")
        print(f"Teams: Blue (Speed), Red (Combat), Green (Intelligence), Yellow (Endurance)")
        print(f"Warriors per team: {config.initial_warriors_per_team}")
        print(f"Max generations: {config.max_generations}")
        print("-" * 60)
    
    def initialize_war(self):
        """Initialize the war environment and warriors"""
        self.environment = WarEnvironment(
            self.config.environment_width,
            self.config.environment_height
        )
        
        # Clear default warriors and create neural warriors
        self.environment.warriors = []
        
        for team in TeamType:
            for _ in range(self.config.initial_warriors_per_team):
                warrior = self._create_neural_warrior(team, generation=1)
                self.environment.warriors.append(warrior)
        
        self.warriors = self.environment.warriors[:]
        print(f"War initialized with {len(self.warriors)} neural warriors")
    
    def _create_neural_warrior(self, team: TeamType, generation: int = 1) -> NeuralWarrior:
        """Create a neural warrior with team-appropriate placement"""
        territory = self.environment.territories[team]
        
        # Random position within team territory
        angle = random.uniform(0, 2 * math.pi)
        radius = random.uniform(5, territory['radius'])
        
        pos = Position(
            territory['x'] + math.cos(angle) * radius,
            territory['y'] + math.sin(angle) * radius
        )
        
        # Keep within bounds
        pos.x = max(10, min(self.environment.width - 10, pos.x))
        pos.y = max(10, min(self.environment.height - 10, pos.y))
        
        warrior = NeuralWarrior(
            team, pos, 
            random.randint(10000, 99999),
            WarriorNeuralConfig(),
            generation
        )
        
        return warrior
    
    def run_generation(self) -> Optional[TeamType]:
        """Run a single generation of the war simulation"""
        # Initialize war environment if not already done
        if self.environment is None:
            self.initialize_war()
        
        print(f"\n🔥 GENERATION {self.generation + 1} BEGINS 🔥")
        
        step = 0
        winner = None
        
        while step < self.config.generation_length and not winner:
            # Simulation step
            winner = self.environment.step()
            
            # Update warrior fitness
            for warrior in self.environment.warriors:
                if warrior.is_alive and hasattr(warrior, 'update_war_fitness'):
                    warrior.update_war_fitness(self.environment)
            
            # Periodic status updates
            if step % self.config.analysis_interval == 0:
                self._print_battle_status(step)
            
            step += 1
        
        # Record generation statistics
        stats = self.statistics.record_generation(
            self.generation, self.environment, self.environment.warriors
        )
        
        print(f"\n📊 GENERATION {self.generation + 1} COMPLETE")
        self._print_generation_summary(stats)
        
        if winner:
            print(f"🏆 VICTORY! {winner.value.upper()} TEAM WINS GENERATION {self.generation + 1}!")
            return winner
        
        return None
    
    def evolve_population(self):
        """Evolve the population to the next generation"""
        if self.generation >= self.config.max_generations - 1:
            return
        
        print(f"\n🧬 EVOLVING GENERATION {self.generation + 1} → {self.generation + 2}")
        
        # Collect all living warriors
        survivors = [w for w in self.environment.warriors if w.is_alive]
        
        if len(survivors) < 4:  # Need minimum survivors
            print("⚠️  Insufficient survivors for evolution - restarting with new population")
            self.initialize_war()
            return
        
        # Create next generation using genetic algorithm
        next_generation = []
        
        for team in TeamType:
            team_survivors = [w for w in survivors if w.team_type == team]
            target_count = self.config.initial_warriors_per_team
            
            if not team_survivors:
                # Team extinct - create new random warriors
                print(f"💀 {team.value.upper()} TEAM EXTINCT - Creating new population")
                for _ in range(target_count):
                    new_warrior = self._create_neural_warrior(team, self.generation + 2)
                    next_generation.append(new_warrior)
            else:
                # Evolve existing population
                evolved_warriors = self._evolve_team(team_survivors, target_count)
                next_generation.extend(evolved_warriors)
        
        # Create new environment with evolved population
        self.environment = WarEnvironment(
            self.config.environment_width,
            self.config.environment_height
        )
        self.environment.warriors = next_generation
        self.warriors = next_generation[:]
        
        self.generation += 1
        print(f"✨ Evolution complete: {len(next_generation)} warriors ready for battle")
    
    def _evolve_team(self, survivors: List[NeuralWarrior], target_count: int) -> List[NeuralWarrior]:
        """Evolve a specific team's population"""
        team = survivors[0].team_type
        evolved_warriors = []
        
        # Sort by fitness
        survivors.sort(key=lambda w: w.brain.fitness_score, reverse=True)
        
        # Elite survival (top 20%)
        elite_count = max(1, int(target_count * 0.2))
        for i in range(min(elite_count, len(survivors))):
            elite = survivors[i]
            # Create elite copy with slight mutations
            elite_copy = self._create_neural_warrior(team, elite.generation + 1)
            elite_copy.brain = elite.brain.copy()
            elite_copy.special_traits = elite.special_traits.copy()
            
            # Light mutation for elites
            elite_copy.brain.mutate()
            elite_copy.evolve_traits(0.05)
            
            evolved_warriors.append(elite_copy)
        
        # Reproduction from best performers
        while len(evolved_warriors) < target_count:
            if len(survivors) >= 2:
                # Select two parents via tournament selection
                parent1 = self._tournament_selection(survivors, 3)
                parent2 = self._tournament_selection(survivors, 3)
                
                # Create offspring
                offspring = self._create_neural_warrior(team, max(parent1.generation, parent2.generation) + 1)
                
                # Crossover neural networks
                offspring.brain = self._crossover_networks(parent1.brain, parent2.brain)
                offspring.brain.mutate()
                
                # Crossover and mutate traits
                offspring.special_traits = self._crossover_traits(parent1.special_traits, parent2.special_traits)
                offspring.evolve_traits(0.1)
                
                evolved_warriors.append(offspring)
            else:
                # Single parent reproduction with mutation
                parent = random.choice(survivors)
                offspring = self._create_neural_warrior(team, parent.generation + 1)
                offspring.brain = parent.brain.copy()
                offspring.brain.mutate()
                offspring.special_traits = parent.special_traits.copy()
                offspring.evolve_traits(0.15)
                evolved_warriors.append(offspring)
        
        return evolved_warriors
    
    def _tournament_selection(self, warriors: List[NeuralWarrior], tournament_size: int) -> NeuralWarrior:
        """Select warrior via tournament selection"""
        tournament = random.sample(warriors, min(tournament_size, len(warriors)))
        return max(tournament, key=lambda w: w.brain.fitness_score)
    
    def _crossover_networks(self, parent1_brain, parent2_brain):
        """Crossover two neural networks"""
        offspring_brain = parent1_brain.copy()
        
        # Blend weights
        alpha = random.random()
        offspring_brain.weights_input_hidden = (
            alpha * parent1_brain.weights_input_hidden +
            (1 - alpha) * parent2_brain.weights_input_hidden
        )
        offspring_brain.weights_hidden_output = (
            alpha * parent1_brain.weights_hidden_output +
            (1 - alpha) * parent2_brain.weights_hidden_output
        )
        
        return offspring_brain
    
    def _crossover_traits(self, traits1: Dict[str, float], traits2: Dict[str, float]) -> Dict[str, float]:
        """Crossover trait dictionaries"""
        offspring_traits = {}
        for trait in traits1:
            if random.random() < 0.5:
                offspring_traits[trait] = traits1[trait]
            else:
                offspring_traits[trait] = traits2[trait]
        return offspring_traits
    
    def _print_battle_status(self, step: int):
        """Print current battle status"""
        war_stats = self.environment.get_war_stats()
        print(f"Step {step:4d} | ", end="")
        
        for team in TeamType:
            team_data = war_stats['teams'][team.value]
            color_code = {'blue': '🔵', 'red': '🔴', 'green': '🟢', 'yellow': '🟡'}
            emoji = color_code.get(team_data['color'], '⚪')
            print(f"{emoji} {team_data['count']:2d} ", end="")
        
        total_warriors = sum(war_stats['teams'][team.value]['count'] for team in TeamType)
        print(f"| Total: {total_warriors}")
    
    def _print_generation_summary(self, stats: Dict[str, Any]):
        """Print comprehensive generation summary"""
        print("\n" + "="*60)
        print("GENERATION SUMMARY")
        print("="*60)
        
        for team in TeamType:
            team_stats = stats['team_performance'][team.value]
            color_emoji = {'blue_team': '🔵', 'red_team': '🔴', 'green_team': '🟢', 'yellow_team': '🟡'}
            emoji = color_emoji.get(team.value, '⚪')
            
            print(f"{emoji} {team.value.upper().replace('_', ' ')}:")
            print(f"   Population: {stats['team_counts'][team.value]}")
            print(f"   Avg Kills: {team_stats['avg_kills']:.1f}")
            print(f"   Avg Fitness: {team_stats['avg_fitness']:.1f}")
            print(f"   Avg Generation: {team_stats['avg_generation']:.1f}")
            
            if team_stats['trait_averages']:
                trait_str = ", ".join([f"{k}:{v:.2f}" for k, v in team_stats['trait_averages'].items()])
                print(f"   Traits: {trait_str}")
            print()
    
    def run_war_simulation(self):
        """Run the complete war simulation"""
        print("🚀 STARTING MULTI-TEAM WAR EVOLUTION SIMULATION 🚀\n")
        
        self.initialize_war()
        
        overall_winner = None
        generation_winners = []
        
        for gen in range(self.config.max_generations):
            self.generation = gen
            
            # Run generation
            generation_winner = self.run_generation()
            if generation_winner:
                generation_winners.append(generation_winner)
            
            # Check for overall victory (team wins multiple generations)
            if generation_winners.count(generation_winner) >= 3:
                overall_winner = generation_winner
                break
            
            # Evolve for next generation
            if gen < self.config.max_generations - 1:
                self.evolve_population()
        
        # Final results
        self._print_final_results(overall_winner, generation_winners)
    
    def _print_final_results(self, overall_winner: Optional[TeamType], 
                           generation_winners: List[TeamType]):
        """Print final simulation results"""
        print("\n" + "🏆"*60)
        print("FINAL WAR SIMULATION RESULTS")
        print("🏆"*60)
        
        if overall_winner:
            color_emoji = {'blue_team': '🔵', 'red_team': '🔴', 'green_team': '🟢', 'yellow_team': '🟡'}
            emoji = color_emoji.get(overall_winner.value, '⚪')
            print(f"\n🎉 ULTIMATE VICTOR: {emoji} {overall_winner.value.upper().replace('_', ' ')} 🎉")
        else:
            print("\n🤝 NO DECISIVE VICTOR - WAR CONTINUES...")
        
        print(f"\nGeneration winners: {[w.value for w in generation_winners]}")
        print(f"Total generations: {self.generation + 1}")
        
        # Team statistics summary
        if self.statistics.generation_stats:
            final_stats = self.statistics.generation_stats[-1]
            print("\nFinal Team Statistics:")
            for team in TeamType:
                team_stats = final_stats['team_performance'][team.value]
                color_emoji = {'blue_team': '🔵', 'red_team': '🔴', 'green_team': '🟢', 'yellow_team': '🟡'}
                emoji = color_emoji.get(team.value, '⚪')
                print(f"{emoji} {team.value.upper().replace('_', ' ')}: "
                      f"Pop={final_stats['team_counts'][team.value]}, "
                      f"Fitness={team_stats['avg_fitness']:.1f}")
        
        print("\n" + "🏆"*60)

def main():
    """Main entry point for war simulation"""
    parser = argparse.ArgumentParser(description='Multi-Team War Evolution Simulation')
    parser.add_argument('--generations', type=int, default=50, 
                       help='Maximum number of generations')
    parser.add_argument('--warriors', type=int, default=10,
                       help='Initial warriors per team')
    parser.add_argument('--size', type=int, default=400,
                       help='Environment size (square)')
    parser.add_argument('--mutation', type=float, default=0.25,
                       help='Mutation rate')
    parser.add_argument('--analysis', action='store_true',
                       help='Run with detailed analysis')
    parser.add_argument('--fast', action='store_true',
                       help='Run faster simulation with less output')
    
    args = parser.parse_args()
    
    # Create configuration
    config = WarSimulationConfig()
    config.max_generations = args.generations
    config.initial_warriors_per_team = args.warriors
    config.environment_width = args.size
    config.environment_height = args.size
    config.mutation_rate = args.mutation
    
    if args.fast:
        config.analysis_interval = 500
        config.generation_length = 1000
    
    if args.analysis:
        config.analysis_interval = 50
        config.show_visualization = True
    
    # Run simulation
    simulation = WarSimulation(config)
    simulation.run_war_simulation()

if __name__ == "__main__":
    main()
