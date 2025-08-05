"""
AI Ecosystem Simulation - Phase 1
Basic environment with herbivores and carnivores
"""
import random
import math
from dataclasses import dataclass
from typing import List, Tuple, Optional
from enum import Enum

class SpeciesType(Enum):
    HERBIVORE = "herbivore"
    CARNIVORE = "carnivore"
    
class TeamType(Enum):
    BLUE_TEAM = "blue_team"      # Speed & Agility specialists
    RED_TEAM = "red_team"        # Strength & Combat specialists  
    GREEN_TEAM = "green_team"    # Intelligence & Strategy specialists
    YELLOW_TEAM = "yellow_team"  # Endurance & Resource specialists

class CombatResult(Enum):
    VICTORY = "victory"
    DEFEAT = "defeat"
    ESCAPE = "escape"
    STALEMATE = "stalemate"

@dataclass
class Position:
    x: float
    y: float
    
    def distance_to(self, other: 'Position') -> float:
        return math.sqrt((self.x - other.x)**2 + (self.y - other.y)**2)

@dataclass
class Food:
    position: Position
    energy_value: int = 40  # Increased from 20 - more rewarding food!
    regeneration_time: int = 100  # Steps until food respawns
    current_regen: int = 0
    is_available: bool = True

class Agent:
    def __init__(self, species_type: SpeciesType, position: Position, agent_id: int):
        self.id = agent_id
        self.species_type = species_type
        self.position = position
        self.energy = 150  # Increased starting energy for better survival
        self.age = 0
        self.is_alive = True
        self.reproduction_cooldown = 0
        
        # Species-specific attributes (BALANCED FOR LEARNING)
        if species_type == SpeciesType.HERBIVORE:
            self.max_energy = 200  # Increased from 120
            self.reproduction_threshold = 120  # Increased from 80
            self.reproduction_cost = 50  # Increased from 40
            self.energy_decay = 0.5  # Reduced from 1 - KEY CHANGE!
            self.speed = 2.0
            self.vision_range = 15.0
            self.size = 1.0
        else:  # CARNIVORE
            self.max_energy = 250  # Increased from 150
            self.reproduction_threshold = 150  # Increased from 100
            self.reproduction_cost = 70  # Increased from 60
            self.energy_decay = 0.8  # Reduced from 2 - KEY CHANGE!
            self.speed = 3.0
            self.vision_range = 20.0
            self.size = 1.5
    
    def move_towards(self, target: Position, speed_multiplier: float = 1.0):
        """Move towards a target position"""
        if self.position.distance_to(target) < 0.1:
            return
            
        dx = target.x - self.position.x
        dy = target.y - self.position.y
        distance = math.sqrt(dx**2 + dy**2)
        
        if distance > 0:
            move_speed = self.speed * speed_multiplier
            self.position.x += (dx / distance) * move_speed
            self.position.y += (dy / distance) * move_speed
    
    def move_away_from(self, threat: Position, speed_multiplier: float = 1.5):
        """Move away from a threatening position"""
        dx = self.position.x - threat.x
        dy = self.position.y - threat.y
        distance = math.sqrt(dx**2 + dy**2)
        
        if distance > 0:
            move_speed = self.speed * speed_multiplier
            self.position.x += (dx / distance) * move_speed
            self.position.y += (dy / distance) * move_speed
    
    def random_move(self):
        """Move in a random direction"""
        angle = random.uniform(0, 2 * math.pi)
        move_speed = self.speed * 0.5
        self.position.x += math.cos(angle) * move_speed
        self.position.y += math.sin(angle) * move_speed
    
    def can_reproduce(self) -> bool:
        return (self.energy >= self.reproduction_threshold and 
                self.reproduction_cooldown <= 0 and 
                self.age > 50)
    
    def reproduce(self) -> 'Agent':
        """Create a new agent of the same species"""
        if not self.can_reproduce():
            return None
            
        self.energy -= self.reproduction_cost
        self.reproduction_cooldown = 200
        
        # Offspring spawns nearby
        offspring_pos = Position(
            self.position.x + random.uniform(-5, 5),
            self.position.y + random.uniform(-5, 5)
        )
        
        return Agent(self.species_type, offspring_pos, random.randint(10000, 99999))
    
    def update(self):
        """Update agent state each time step"""
        self.age += 1
        self.energy -= self.energy_decay
        
        if self.reproduction_cooldown > 0:
            self.reproduction_cooldown -= 1
        
        # Death conditions
        if self.energy <= 0 or self.age > 2000:
            self.is_alive = False

class WarriorAgent(Agent):
    """Enhanced Agent for multi-team warfare simulation"""
    
    def __init__(self, team_type: TeamType, position: Position, agent_id: int):
        # Initialize with a dummy species type for parent class
        super().__init__(SpeciesType.HERBIVORE, position, agent_id)
        
        # Override with team-specific attributes
        self.team_type = team_type
        self.species_type = team_type  # For compatibility
        
        # Combat attributes
        self.health = 100
        self.max_health = 100
        self.armor = 0
        self.damage = 10
        self.combat_cooldown = 0
        self.kills = 0
        self.combat_experience = 0
        
        # Team-specific evolutionary traits
        self.special_traits = self._initialize_team_traits()
        
        # Combat history for fitness
        self.battles_won = 0
        self.battles_lost = 0
        self.damage_dealt = 0
        self.damage_taken = 0
        
        # Initialize team-specific base stats
        self._set_team_attributes()
    
    def _initialize_team_traits(self) -> dict:
        """Initialize team-specific evolutionary traits"""
        base_traits = {
            'aggression': 0.5,
            'intelligence': 0.5,
            'endurance': 0.5,
            'agility': 0.5,
            'cooperation': 0.5,
            'stealth': 0.5
        }
        
        # Team-specific trait bonuses
        if self.team_type == TeamType.BLUE_TEAM:
            base_traits['agility'] = 0.8
            base_traits['stealth'] = 0.7
        elif self.team_type == TeamType.RED_TEAM:
            base_traits['aggression'] = 0.8
            base_traits['endurance'] = 0.7
        elif self.team_type == TeamType.GREEN_TEAM:
            base_traits['intelligence'] = 0.8
            base_traits['cooperation'] = 0.7
        elif self.team_type == TeamType.YELLOW_TEAM:
            base_traits['endurance'] = 0.8
            base_traits['intelligence'] = 0.6
        
        return base_traits
    
    def _set_team_attributes(self):
        """Set team-specific base attributes"""
        if self.team_type == TeamType.BLUE_TEAM:  # Speed & Agility
            self.max_energy = 150
            self.speed = 3.5
            self.vision_range = 18.0
            self.energy_decay = 0.7
            self.damage = 8
            self.armor = 5
            
        elif self.team_type == TeamType.RED_TEAM:  # Strength & Combat
            self.max_energy = 200
            self.speed = 2.5
            self.vision_range = 16.0
            self.energy_decay = 1.0
            self.damage = 15
            self.armor = 12
            self.max_health = 120
            self.health = 120
            
        elif self.team_type == TeamType.GREEN_TEAM:  # Intelligence & Strategy
            self.max_energy = 180
            self.speed = 2.8
            self.vision_range = 22.0
            self.energy_decay = 0.6
            self.damage = 10
            self.armor = 8
            
        elif self.team_type == TeamType.YELLOW_TEAM:  # Endurance & Resources
            self.max_energy = 250
            self.speed = 2.2
            self.vision_range = 15.0
            self.energy_decay = 0.4
            self.damage = 9
            self.armor = 10
            self.reproduction_threshold = 100
            self.reproduction_cost = 40
        
        # Set energy to max for all teams
        self.energy = self.max_energy
    
    def attack(self, target: 'WarriorAgent') -> CombatResult:
        """Attack another warrior agent"""
        if self.combat_cooldown > 0 or not target.is_alive:
            return CombatResult.STALEMATE
        
        if target.team_type == self.team_type:
            return CombatResult.STALEMATE  # No friendly fire
        
        # Calculate damage with traits
        base_damage = self.damage
        trait_modifier = 1.0 + (self.special_traits['aggression'] - 0.5)
        actual_damage = max(1, int(base_damage * trait_modifier - target.armor))
        
        # Apply damage
        target.health -= actual_damage
        target.damage_taken += actual_damage
        self.damage_dealt += actual_damage
        
        # Combat experience
        self.combat_experience += 1
        target.combat_experience += 1
        
        # Set cooldowns
        self.combat_cooldown = 10
        
        # Check for kill
        if target.health <= 0:
            target.is_alive = False
            self.kills += 1
            self.battles_won += 1
            target.battles_lost += 1
            return CombatResult.VICTORY
        else:
            return CombatResult.DEFEAT
    
    def evolve_traits(self, mutation_strength: float = 0.1):
        """Evolve special traits based on performance"""
        for trait in self.special_traits:
            if random.random() < 0.3:  # 30% chance to mutate each trait
                mutation = random.gauss(0, mutation_strength)
                self.special_traits[trait] = max(0.0, min(1.0, 
                    self.special_traits[trait] + mutation))
    
    def get_team_color(self) -> str:
        """Return color for visualization"""
        color_map = {
            TeamType.BLUE_TEAM: 'blue',
            TeamType.RED_TEAM: 'red', 
            TeamType.GREEN_TEAM: 'green',
            TeamType.YELLOW_TEAM: 'yellow'
        }
        return color_map.get(self.team_type, 'gray')
    
    def update(self):
        """Update warrior agent state"""
        super().update()
        
        # Reduce combat cooldown
        if self.combat_cooldown > 0:
            self.combat_cooldown -= 1
        
        # Health regeneration (slow)
        if self.health < self.max_health and self.age % 50 == 0:
            self.health = min(self.max_health, self.health + 1)
        
        # Death from health loss
        if self.health <= 0:
            self.is_alive = False

class Environment:
    def __init__(self, width: int = 200, height: int = 200):
        self.width = width
        self.height = height
        self.agents: List[Agent] = []
        self.food_sources: List[Food] = []
        self.time_step = 0
        self.next_agent_id = 1
        
        self._initialize_food()
        self._initialize_agents()
    
    def _initialize_food(self):
        """Create initial food sources distributed across the environment"""
        num_food_sources = 50
        for _ in range(num_food_sources):
            pos = Position(
                random.uniform(10, self.width - 10),
                random.uniform(10, self.height - 10)
            )
            self.food_sources.append(Food(pos))
    
    def _initialize_agents(self):
        """Create initial population of herbivores and carnivores"""
        # Start with more herbivores than carnivores
        for _ in range(20):
            pos = Position(
                random.uniform(10, self.width - 10),
                random.uniform(10, self.height - 10)
            )
            herbivore = Agent(SpeciesType.HERBIVORE, pos, self.next_agent_id)
            self.agents.append(herbivore)
            self.next_agent_id += 1
        
        for _ in range(8):
            pos = Position(
                random.uniform(10, self.width - 10),
                random.uniform(10, self.height - 10)
            )
            carnivore = Agent(SpeciesType.CARNIVORE, pos, self.next_agent_id)
            self.agents.append(carnivore)
            self.next_agent_id += 1
    
    def add_agent(self, agent: Agent):
        """Add an agent to the environment"""
        self.agents.append(agent)
    
    def add_food(self, count: int = 1):
        """Add food sources to the environment with enhanced distribution"""
        # ENHANCED: Create clustered food distribution away from boundaries
        if count <= 8:  # For small amounts, use clustered approach
            self._add_clustered_food(count)
        else:  # For larger amounts, use mixed approach
            clusters = count // 4
            self._add_clustered_food(clusters * 4)
            # Add remaining scattered
            remaining = count - (clusters * 4)
            for _ in range(remaining):
                pos = Position(
                    random.uniform(self.width * 0.25, self.width * 0.75),
                    random.uniform(self.height * 0.25, self.height * 0.75)
                )
                food = Food(pos)
                food.regeneration_time = 120  # Slightly slower regeneration
                self.food_sources.append(food)
    
    def _add_clustered_food(self, count: int):
        """Add food in clusters away from boundaries"""
        num_clusters = max(1, count // 4)
        items_per_cluster = count // num_clusters
        
        for cluster in range(num_clusters):
            # Place cluster center in safe zone (away from boundaries)
            center_x = random.uniform(self.width * 0.3, self.width * 0.7)
            center_y = random.uniform(self.height * 0.3, self.height * 0.7)
            
            # Create cluster of food around center
            for _ in range(items_per_cluster):
                # Cluster radius
                cluster_radius = 12
                offset_x = random.uniform(-cluster_radius, cluster_radius)
                offset_y = random.uniform(-cluster_radius, cluster_radius)
                
                # Ensure food stays in safe zone
                food_x = max(self.width * 0.2, min(self.width * 0.8, center_x + offset_x))
                food_y = max(self.height * 0.2, min(self.height * 0.8, center_y + offset_y))
                
                food = Food(Position(food_x, food_y))
                food.regeneration_time = 120  # Slower regeneration for balance
                self.food_sources.append(food)
    
    def get_neural_stats(self) -> dict:
        """Get neural network statistics for agents"""
        from src.neural.neural_agents import NeuralAgent
        
        neural_agents = [agent for agent in self.agents if isinstance(agent, NeuralAgent)]
        
        if not neural_agents:
            return {
                'herbivore_count': len([a for a in self.agents if a.species_type == SpeciesType.HERBIVORE]),
                'carnivore_count': len([a for a in self.agents if a.species_type == SpeciesType.CARNIVORE]),
                'avg_neural_fitness': 0,
                'avg_decisions_made': 0
            }
        
        herbivores = [a for a in neural_agents if a.species_type == SpeciesType.HERBIVORE]
        carnivores = [a for a in neural_agents if a.species_type == SpeciesType.CARNIVORE]
        
        total_fitness = sum(agent.brain.fitness_score for agent in neural_agents)
        avg_fitness = total_fitness / len(neural_agents) if neural_agents else 0
        
        total_decisions = sum(getattr(agent.brain, 'decisions_made', 0) for agent in neural_agents)
        avg_decisions = total_decisions / len(neural_agents) if neural_agents else 0
        
        return {
            'herbivore_count': len(herbivores),
            'carnivore_count': len(carnivores),
            'avg_neural_fitness': avg_fitness,
            'avg_decisions_made': avg_decisions,
            'total_agents': len(neural_agents)
        }
    
    def keep_agent_in_bounds(self, agent: Agent):
        """Ensure agent stays within environment boundaries"""
        agent.position.x = max(0, min(self.width, agent.position.x))
        agent.position.y = max(0, min(self.height, agent.position.y))
    
    def find_nearest_food(self, agent: Agent) -> Optional[Food]:
        """Find the nearest available food source within vision range"""
        nearest_food = None
        nearest_distance = float('inf')
        
        for food in self.food_sources:
            if food.is_available:
                distance = agent.position.distance_to(food.position)
                if distance <= agent.vision_range and distance < nearest_distance:
                    nearest_food = food
                    nearest_distance = distance
        
        return nearest_food
    
    def find_nearest_prey(self, predator: Agent) -> Optional[Agent]:
        """Find the nearest herbivore within vision range"""
        if predator.species_type != SpeciesType.CARNIVORE:
            return None
            
        nearest_prey = None
        nearest_distance = float('inf')
        
        for agent in self.agents:
            if (agent.species_type == SpeciesType.HERBIVORE and 
                agent.is_alive and agent != predator):
                distance = predator.position.distance_to(agent.position)
                if distance <= predator.vision_range and distance < nearest_distance:
                    nearest_prey = agent
                    nearest_distance = distance
        
        return nearest_prey

class WarEnvironment(Environment):
    """Enhanced environment for multi-team warfare simulation"""
    
    def __init__(self, width: int = 300, height: int = 300):
        self.width = width
        self.height = height
        self.warriors: List[WarriorAgent] = []
        self.food_sources: List[Food] = []
        self.time_step = 0
        self.next_agent_id = 1
        
        # War-specific tracking
        self.team_stats = {
            TeamType.BLUE_TEAM: {'count': 0, 'kills': 0, 'territory': 0},
            TeamType.RED_TEAM: {'count': 0, 'kills': 0, 'territory': 0},
            TeamType.GREEN_TEAM: {'count': 0, 'kills': 0, 'territory': 0},
            TeamType.YELLOW_TEAM: {'count': 0, 'kills': 0, 'territory': 0}
        }
        
        # Team territories (spawn zones)
        self.territories = {
            TeamType.BLUE_TEAM: {'x': width*0.2, 'y': height*0.2, 'radius': 30},
            TeamType.RED_TEAM: {'x': width*0.8, 'y': height*0.2, 'radius': 30},
            TeamType.GREEN_TEAM: {'x': width*0.2, 'y': height*0.8, 'radius': 30},
            TeamType.YELLOW_TEAM: {'x': width*0.8, 'y': height*0.8, 'radius': 30}
        }
        
        self._initialize_war_environment()
    
    def _initialize_war_environment(self):
        """Initialize the war environment with teams and resources"""
        # Create initial warriors for each team
        for team_type in TeamType:
            self._spawn_team(team_type, 8)  # 8 warriors per team
        
        # Create strategic food sources
        self._initialize_strategic_food()
    
    def _spawn_team(self, team_type: TeamType, count: int):
        """Spawn warriors for a specific team in their territory"""
        territory = self.territories[team_type]
        
        for _ in range(count):
            # Spawn within team territory
            angle = random.uniform(0, 2 * math.pi)
            radius = random.uniform(5, territory['radius'])
            
            pos = Position(
                territory['x'] + math.cos(angle) * radius,
                territory['y'] + math.sin(angle) * radius
            )
            
            # Keep within bounds
            pos.x = max(10, min(self.width - 10, pos.x))
            pos.y = max(10, min(self.height - 10, pos.y))
            
            warrior = WarriorAgent(team_type, pos, self.next_agent_id)
            self.warriors.append(warrior)
            self.next_agent_id += 1
    
    def _initialize_strategic_food(self):
        """Create strategic food placement to encourage conflict"""
        # Central contested resources
        center_x, center_y = self.width // 2, self.height // 2
        for _ in range(15):
            pos = Position(
                center_x + random.uniform(-40, 40),
                center_y + random.uniform(-40, 40)
            )
            self.food_sources.append(Food(pos, energy_value=60))  # High-value food
        
        # Scattered resources
        for _ in range(25):
            pos = Position(
                random.uniform(50, self.width - 50),
                random.uniform(50, self.height - 50)
            )
            self.food_sources.append(Food(pos, energy_value=30))
    
    def step(self):
        """Execute one simulation step with combat"""
        self.time_step += 1
        
        # Update all warriors
        for warrior in self.warriors[:]:  # Copy list to avoid modification issues
            if warrior.is_alive:
                warrior.update()
                self.keep_agent_in_bounds(warrior)
                
                # Neural decision making (if warrior has neural network)
                if hasattr(warrior, 'neural_move'):
                    offspring = warrior.neural_move(self)
                    if offspring:
                        self.warriors.append(offspring)
                else:
                    # Basic AI behavior
                    self._basic_warrior_ai(warrior)
            else:
                self.warriors.remove(warrior)
        
        # Process combat
        self._process_combat()
        
        # Update food
        self._update_food()
        
        # Update team statistics
        self._update_team_stats()
        
        # Check victory conditions
        return self._check_victory()
    
    def _update_food(self):
        """Update food sources"""
        for food in self.food_sources:
            if not food.is_available:
                food.current_regen += 1
                if food.current_regen >= food.regeneration_time:
                    food.is_available = True
                    food.current_regen = 0
    
    def keep_agent_in_bounds(self, agent):
        """Ensure agent stays within environment boundaries"""
        agent.position.x = max(0, min(self.width, agent.position.x))
        agent.position.y = max(0, min(self.height, agent.position.y))
    
    def find_nearest_food(self, agent) -> Optional['Food']:
        """Find the nearest available food source within vision range"""
        nearest_food = None
        nearest_distance = float('inf')
        
        for food in self.food_sources:
            if food.is_available:
                distance = agent.position.distance_to(food.position)
                if distance <= agent.vision_range and distance < nearest_distance:
                    nearest_food = food
                    nearest_distance = distance
        
        return nearest_food
    
    def _basic_warrior_ai(self, warrior: WarriorAgent):
        """Basic AI for warriors without neural networks"""
        # Look for enemies
        enemy = self._find_nearest_enemy(warrior)
        if enemy and warrior.position.distance_to(enemy.position) <= warrior.vision_range:
            if warrior.position.distance_to(enemy.position) <= 5:
                # Attack if close
                warrior.attack(enemy)
            else:
                # Move towards enemy
                warrior.move_towards(enemy.position)
        else:
            # Look for food if no enemies
            food = self.find_nearest_food(warrior)
            if food:
                warrior.move_towards(food.position)
            else:
                warrior.random_move()
    
    def _find_nearest_enemy(self, warrior: WarriorAgent) -> Optional[WarriorAgent]:
        """Find nearest enemy warrior"""
        nearest_enemy = None
        nearest_distance = float('inf')
        
        for other in self.warriors:
            if (other.team_type != warrior.team_type and 
                other.is_alive and other != warrior):
                distance = warrior.position.distance_to(other.position)
                if distance < nearest_distance:
                    nearest_enemy = other
                    nearest_distance = distance
        
        return nearest_enemy
    
    def _process_combat(self):
        """Process combat between nearby warriors"""
        for i, warrior1 in enumerate(self.warriors):
            if not warrior1.is_alive or warrior1.combat_cooldown > 0:
                continue
                
            for warrior2 in self.warriors[i+1:]:
                if not warrior2.is_alive or warrior2.team_type == warrior1.team_type:
                    continue
                
                distance = warrior1.position.distance_to(warrior2.position)
                if distance <= 8:  # Combat range
                    # Both warriors can attack
                    result1 = warrior1.attack(warrior2)
                    if warrior2.is_alive and warrior2.combat_cooldown == 0:
                        result2 = warrior2.attack(warrior1)
    
    def _update_team_stats(self):
        """Update team statistics"""
        for team_type in TeamType:
            team_warriors = [w for w in self.warriors if w.team_type == team_type and w.is_alive]
            self.team_stats[team_type]['count'] = len(team_warriors)
            self.team_stats[team_type]['kills'] = sum(w.kills for w in team_warriors)
    
    def _check_victory(self) -> Optional[TeamType]:
        """Check if any team has won"""
        alive_teams = set()
        for warrior in self.warriors:
            if warrior.is_alive:
                alive_teams.add(warrior.team_type)
        
        if len(alive_teams) <= 1:
            return list(alive_teams)[0] if alive_teams else None
        
        return None
    
    def get_war_stats(self) -> dict:
        """Get comprehensive war statistics"""
        stats = {
            'time_step': self.time_step,
            'teams': {},
            'total_warriors': len([w for w in self.warriors if w.is_alive])
        }
        
        for team_type in TeamType:
            team_warriors = [w for w in self.warriors if w.team_type == team_type and w.is_alive]
            stats['teams'][team_type.value] = {
                'count': len(team_warriors),
                'total_kills': sum(w.kills for w in team_warriors),
                'avg_health': sum(w.health for w in team_warriors) / len(team_warriors) if team_warriors else 0,
                'avg_energy': sum(w.energy for w in team_warriors) / len(team_warriors) if team_warriors else 0,
                'color': team_warriors[0].get_team_color() if team_warriors else 'gray'
            }
        
        return stats
