"""
Neural Warrior Agents - Multi-team War Simulation
Combines neural network intelligence with team-based combat
"""
from src.core.ecosystem import WarriorAgent, TeamType, Position, WarEnvironment, CombatResult
from src.neural.neural_network import NeuralNetwork, NeuralNetworkConfig, SensorSystem
import random
import math
import time
import numpy as np
from typing import List, Optional, Dict, Any

class WarriorNeuralConfig(NeuralNetworkConfig):
    """Enhanced neural network configuration for warrior agents"""
    
    def __init__(self):
        super().__init__()
        # Enhanced inputs for warfare
        self.input_size = 25  # More inputs for combat awareness
        self.hidden_size = 20  # Larger brain for complex decisions
        self.output_size = 8   # Additional outputs for combat actions
        
        # War-specific mutation rates
        self.mutation_rate = 0.25  # Higher mutation for rapid adaptation
        self.mutation_strength = 0.4  # Stronger mutations for dramatic changes

class NeuralWarrior(WarriorAgent):
    """Warrior Agent with neural network-based decision making for combat"""
    
    def __init__(self, team_type: TeamType, position: Position, agent_id: int, 
                 neural_config: WarriorNeuralConfig = None, generation: int = 1):
        super().__init__(team_type, position, agent_id)
        
        # Initialize neural network with warfare focus
        if neural_config is None:
            neural_config = WarriorNeuralConfig()
        
        self.brain = NeuralNetwork(neural_config)
        self.generation = generation
        
        # Apply team-specific neural biases
        self._apply_team_neural_bias()
        
        # Enhanced performance tracking for war
        self.lifetime_damage_dealt = 0
        self.lifetime_damage_taken = 0
        self.lifetime_kills = 0
        self.lifetime_battles = 0
        self.survival_time = 0
        self.territory_control_time = 0
        self.offspring_count = 0  # Track reproduction success
        
        # Tactical memory
        self.recent_enemies = []
        self.recent_allies = []
        self.last_combat_result = None
        
        # Team cooperation metrics
        self.ally_assistance_given = 0
        self.ally_assistance_received = 0
    
    def _apply_team_neural_bias(self):
        """Apply team-specific biases to neural network weights"""
        # Modify initial weights based on team specialization
        if self.team_type == TeamType.BLUE_TEAM:  # Speed & Agility
            # Bias towards movement and evasion outputs
            self.brain.weights_hidden_output[:, 0:2] *= 1.3  # Movement outputs
            self.brain.weights_hidden_output[:, 6] *= 1.2    # Evasion output
            
        elif self.team_type == TeamType.RED_TEAM:  # Strength & Combat
            # Bias towards aggression and attack outputs
            self.brain.weights_hidden_output[:, 4] *= 1.4    # Attack output
            self.brain.weights_hidden_output[:, 5] *= 1.2    # Aggression output
            
        elif self.team_type == TeamType.GREEN_TEAM:  # Intelligence & Strategy
            # Bias towards strategic thinking (all outputs balanced but enhanced)
            self.brain.weights_hidden_output *= 1.1
            # Enhance cooperation output
            self.brain.weights_hidden_output[:, 7] *= 1.3
            
        elif self.team_type == TeamType.YELLOW_TEAM:  # Endurance & Resources
            # Bias towards resource gathering and reproduction
            self.brain.weights_hidden_output[:, 2] *= 1.2    # Resource gathering
            self.brain.weights_hidden_output[:, 3] *= 1.3    # Reproduction
    
    def get_war_sensory_inputs(self, environment: WarEnvironment) -> List[float]:
        """Get enhanced sensory inputs for warfare"""
        inputs = []
        
        # Basic position and energy
        inputs.extend([
            self.position.x / environment.width,
            self.position.y / environment.height,
            self.energy / self.max_energy,
            self.health / self.max_health,
            self.age / 1000.0
        ])
        
        # Team-specific traits
        for trait_value in self.special_traits.values():
            inputs.append(trait_value)
        
        # Nearest enemy information
        nearest_enemy = self._find_nearest_enemy(environment)
        if nearest_enemy:
            distance = self.position.distance_to(nearest_enemy.position)
            inputs.extend([
                (nearest_enemy.position.x - self.position.x) / environment.width,
                (nearest_enemy.position.y - self.position.y) / environment.height,
                distance / self.vision_range,
                nearest_enemy.health / nearest_enemy.max_health,
                1.0 if distance <= 8 else 0.0  # In combat range
            ])
        else:
            inputs.extend([0.0, 0.0, 1.0, 0.0, 0.0])
        
        # Nearest ally information
        nearest_ally = self._find_nearest_ally(environment)
        if nearest_ally:
            distance = self.position.distance_to(nearest_ally.position)
            inputs.extend([
                (nearest_ally.position.x - self.position.x) / environment.width,
                (nearest_ally.position.y - self.position.y) / environment.height,
                distance / self.vision_range,
                nearest_ally.health / nearest_ally.max_health
            ])
        else:
            inputs.extend([0.0, 0.0, 1.0, 0.0])
        
        # Nearest food information
        nearest_food = environment.find_nearest_food(self)
        if nearest_food:
            distance = self.position.distance_to(nearest_food.position)
            inputs.extend([
                (nearest_food.position.x - self.position.x) / environment.width,
                (nearest_food.position.y - self.position.y) / environment.height,
                distance / self.vision_range
            ])
        else:
            inputs.extend([0.0, 0.0, 1.0])
        
        # Combat state
        inputs.extend([
            1.0 if self.combat_cooldown > 0 else 0.0,
            self.kills / 10.0,  # Normalized kill count
            len(self.recent_enemies) / 5.0  # Recent enemy encounters
        ])
        
        # Pad or trim to exact input size
        while len(inputs) < self.brain.config.input_size:
            inputs.append(0.0)
        
        return inputs[:self.brain.config.input_size]
    
    def _find_nearest_enemy(self, environment: WarEnvironment) -> Optional['NeuralWarrior']:
        """Find nearest enemy warrior"""
        nearest_enemy = None
        nearest_distance = float('inf')
        
        for warrior in environment.warriors:
            if (warrior.team_type != self.team_type and 
                warrior.is_alive and warrior != self):
                distance = self.position.distance_to(warrior.position)
                if distance <= self.vision_range and distance < nearest_distance:
                    nearest_enemy = warrior
                    nearest_distance = distance
        
        return nearest_enemy
    
    def _find_nearest_ally(self, environment: WarEnvironment) -> Optional['NeuralWarrior']:
        """Find nearest ally warrior"""
        nearest_ally = None
        nearest_distance = float('inf')
        
        for warrior in environment.warriors:
            if (warrior.team_type == self.team_type and 
                warrior.is_alive and warrior != self):
                distance = self.position.distance_to(warrior.position)
                if distance <= self.vision_range and distance < nearest_distance:
                    nearest_ally = warrior
                    nearest_distance = distance
        
        return nearest_ally
    
    def make_war_decision(self, environment: WarEnvironment) -> dict:
        """Use neural network to make warfare decisions"""
        # Get sensory inputs
        sensory_inputs = self.get_war_sensory_inputs(environment)
        
        # Process through neural network
        neural_outputs = self.brain.forward(np.array(sensory_inputs))
        
        # Interpret outputs as war actions
        actions = {
            'move_x': (neural_outputs[0] - 0.5) * 2,  # -1 to 1
            'move_y': (neural_outputs[1] - 0.5) * 2,  # -1 to 1
            'seek_food': neural_outputs[2] > 0.5,
            'should_reproduce': neural_outputs[3] > 0.7,
            'attack_intent': neural_outputs[4] > 0.6,
            'aggression_level': neural_outputs[5],
            'evasion_intent': neural_outputs[6] > 0.5,
            'cooperation_intent': neural_outputs[7] > 0.6
        }
        
        return actions
    
    def neural_move(self, environment: WarEnvironment):
        """Execute movement and actions based on neural network decision"""
        try:
            actions = self.make_war_decision(environment)
            
            # Track action for fitness
            self.last_action = actions
            
            # Movement
            move_x = actions['move_x']
            move_y = actions['move_y']
            
            # Apply team-specific movement modifiers
            speed_modifier = 1.0
            if self.team_type == TeamType.BLUE_TEAM:
                speed_modifier = 1.0 + self.special_traits['agility'] * 0.5
            elif actions['evasion_intent']:
                speed_modifier = 1.2
            
            # Normalize and apply movement
            movement_magnitude = math.sqrt(move_x**2 + move_y**2)
            if movement_magnitude > 0:
                move_x /= movement_magnitude
                move_y /= movement_magnitude
            
            move_distance = self.speed * speed_modifier * 0.6
            self.position.x += move_x * move_distance
            self.position.y += move_y * move_distance
            
            # Combat actions
            if actions['attack_intent']:
                self._neural_combat(environment, actions['aggression_level'])
            
            # Cooperation actions
            if actions['cooperation_intent']:
                self._neural_cooperation(environment)
            
            # Food seeking
            if actions['seek_food'] and self.energy < self.max_energy * 0.7:
                food = environment.find_nearest_food(self)
                if food and self.position.distance_to(food.position) <= 3:
                    self._consume_food(food)
            
            # Reproduction
            if actions['should_reproduce'] and self.can_reproduce():
                return self.neural_reproduce()
            
        except Exception as e:
            # Fallback behavior
            enemy = self._find_nearest_enemy(environment)
            if enemy and self.position.distance_to(enemy.position) <= 10:
                if self.position.distance_to(enemy.position) <= 8:
                    self.attack(enemy)
                else:
                    self.move_towards(enemy.position)
            else:
                self.random_move()
        
        return None
    
    def _neural_combat(self, environment: WarEnvironment, aggression_level: float):
        """Execute neural-network driven combat"""
        enemy = self._find_nearest_enemy(environment)
        if enemy and self.position.distance_to(enemy.position) <= 8:
            # Modify attack based on aggression level and team traits
            damage_modifier = 1.0 + (aggression_level - 0.5) + self.special_traits['aggression'] * 0.3
            
            # Temporary damage boost for this attack
            original_damage = self.damage
            self.damage = int(self.damage * damage_modifier)
            
            result = self.attack(enemy)
            self.last_combat_result = result
            
            # Restore original damage
            self.damage = original_damage
            
            # Track combat experience
            self.lifetime_battles += 1
            if result == CombatResult.VICTORY:
                self.lifetime_kills += 1
    
    def _neural_cooperation(self, environment: WarEnvironment):
        """Execute cooperative behaviors"""
        ally = self._find_nearest_ally(environment)
        if ally and self.position.distance_to(ally.position) <= 15:
            # Share energy if ally is low and we have excess
            if (ally.energy < ally.max_energy * 0.3 and 
                self.energy > self.max_energy * 0.8):
                energy_transfer = min(20, self.energy - self.max_energy * 0.6)
                self.energy -= energy_transfer
                ally.energy += energy_transfer
                self.ally_assistance_given += 1
                ally.ally_assistance_received += 1
    
    def _consume_food(self, food):
        """Consume food with team-specific efficiency"""
        if food.is_available:
            energy_gain = food.energy_value
            
            # Yellow team gets bonus from resources
            if self.team_type == TeamType.YELLOW_TEAM:
                energy_gain = int(energy_gain * (1.0 + self.special_traits['endurance'] * 0.3))
            
            self.energy = min(self.max_energy, self.energy + energy_gain)
            food.is_available = False
            food.current_regen = 0
    
    def neural_reproduce(self) -> 'NeuralWarrior':
        """Create offspring with evolved neural network and traits"""
        if not self.can_reproduce():
            return None
        
        # Energy cost
        self.energy -= self.reproduction_cost
        self.reproduction_cooldown = 150  # Shorter for war
        
        # Create offspring position near parent
        offspring_pos = Position(
            self.position.x + random.uniform(-10, 10),
            self.position.y + random.uniform(-10, 10)
        )
        
        # Create offspring with next generation
        offspring = NeuralWarrior(
            self.team_type,
            offspring_pos,
            random.randint(10000, 99999),
            generation=self.generation + 1
        )
        
        # Inherit and mutate neural network
        offspring.brain = self.brain.copy()
        offspring.brain.mutate()
        
        # Inherit and evolve traits
        for trait in offspring.special_traits:
            # Inherit parent trait with variation
            inherited_value = self.special_traits[trait]
            mutation = random.gauss(0, 0.1)
            offspring.special_traits[trait] = max(0.0, min(1.0, inherited_value + mutation))
        
        # Apply additional team-specific mutations
        self._team_specific_evolution(offspring)
        
        self.offspring_count += 1
        return offspring
    
    def _team_specific_evolution(self, offspring: 'NeuralWarrior'):
        """Apply team-specific evolutionary pressures"""
        if self.team_type == TeamType.BLUE_TEAM:
            # Evolve agility and stealth
            if random.random() < 0.3:
                offspring.special_traits['agility'] = min(1.0, offspring.special_traits['agility'] + 0.1)
            if random.random() < 0.2:
                offspring.special_traits['stealth'] = min(1.0, offspring.special_traits['stealth'] + 0.05)
                
        elif self.team_type == TeamType.RED_TEAM:
            # Evolve aggression and endurance
            if random.random() < 0.3:
                offspring.special_traits['aggression'] = min(1.0, offspring.special_traits['aggression'] + 0.1)
            if random.random() < 0.2:
                offspring.armor += 1
                
        elif self.team_type == TeamType.GREEN_TEAM:
            # Evolve intelligence and cooperation
            if random.random() < 0.3:
                offspring.special_traits['intelligence'] = min(1.0, offspring.special_traits['intelligence'] + 0.1)
            if random.random() < 0.2:
                offspring.vision_range += 1
                
        elif self.team_type == TeamType.YELLOW_TEAM:
            # Evolve endurance and resource efficiency
            if random.random() < 0.3:
                offspring.special_traits['endurance'] = min(1.0, offspring.special_traits['endurance'] + 0.1)
            if random.random() < 0.2:
                offspring.max_energy += 5
                offspring.energy = offspring.max_energy
    
    def update_war_fitness(self, environment: WarEnvironment):
        """Update neural network fitness based on war performance"""
        self.survival_time += 1
        
        # Base survival fitness
        survival_fitness = self.survival_time * 0.1
        
        # Combat performance fitness
        combat_fitness = (self.kills * 15) - (self.battles_lost * 5)
        combat_fitness += (self.damage_dealt * 0.1) - (self.damage_taken * 0.05)
        
        # Team cooperation fitness (especially for Green team)
        cooperation_fitness = (self.ally_assistance_given * 3) + (self.ally_assistance_received * 1)
        if self.team_type == TeamType.GREEN_TEAM:
            cooperation_fitness *= 1.5
        
        # Resource efficiency fitness (especially for Yellow team)
        resource_fitness = (self.energy / self.max_energy) * 5
        if self.team_type == TeamType.YELLOW_TEAM:
            resource_fitness *= 1.3
        
        # Territory control fitness
        territory = environment.territories[self.team_type]
        distance_from_territory = math.sqrt(
            (self.position.x - territory['x'])**2 + 
            (self.position.y - territory['y'])**2
        )
        if distance_from_territory <= territory['radius'] * 2:
            self.territory_control_time += 1
        territory_fitness = self.territory_control_time * 0.05
        
        # Team-specific fitness bonuses
        team_bonus = 0
        if self.team_type == TeamType.BLUE_TEAM:
            # Bonus for successful evasions and hit-and-run tactics
            team_bonus = (self.battles_won - self.battles_lost) * 2
        elif self.team_type == TeamType.RED_TEAM:
            # Bonus for direct combat victories
            team_bonus = self.kills * 5
        elif self.team_type == TeamType.GREEN_TEAM:
            # Bonus for strategic decisions and cooperation
            team_bonus = cooperation_fitness + (self.generation * 2)
        elif self.team_type == TeamType.YELLOW_TEAM:
            # Bonus for longevity and reproduction
            team_bonus = (self.survival_time / 100) + (self.offspring_count * 10)
        
        # Calculate total fitness
        total_fitness = (survival_fitness + combat_fitness + cooperation_fitness + 
                        resource_fitness + territory_fitness + team_bonus)
        
        # Apply trait modifiers
        trait_modifier = sum(self.special_traits.values()) / len(self.special_traits)
        total_fitness *= (0.8 + trait_modifier * 0.4)
        
        # Update brain fitness
        self.brain.fitness_score = max(0, total_fitness)
    
    def update(self):
        """Update neural warrior state"""
        super().update()
        
        # Track recent entities for memory
        self.recent_enemies = self.recent_enemies[-5:]  # Keep only recent 5
        self.recent_allies = self.recent_allies[-5:]    # Keep only recent 5
        
        # Evolve traits slightly over time based on performance
        if self.age % 100 == 0:  # Every 100 steps
            performance_score = (self.kills - self.battles_lost) / max(1, self.age / 100)
            if performance_score > 0.1:  # Good performance
                self.evolve_traits(0.02)  # Small positive evolution
