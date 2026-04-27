from dataclasses import dataclass, field
from typing import List, Optional, Dict, Any
from enum import Enum


class EquipmentType(Enum):
    WEAPON = "weapon"
    ARMOR = "armor"
    ACCESSORY = "accessory"


class SkillType(Enum):
    ACTIVE = "active"
    PASSIVE = "passive"


class QuestStatus(Enum):
    NOT_STARTED = "not_started"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"


@dataclass
class Stats:
    strength: int = 10
    agility: int = 10
    intelligence: int = 10
    vitality: int = 10
    luck: int = 5
    
    @property
    def attack(self) -> int:
        return self.strength * 2
    
    @property
    def defense(self) -> int:
        return self.vitality * 2
    
    @property
    def max_hp(self) -> int:
        return self.vitality * 10
    
    @property
    def max_mp(self) -> int:
        return self.intelligence * 5
    
    @property
    def speed(self) -> int:
        return self.agility
    
    @property
    def crit_chance(self) -> float:
        return self.luck * 0.01


@dataclass
class Skill:
    id: str
    name: str
    description: str
    type: SkillType
    mp_cost: int = 0
    damage: int = 0
    heal: int = 0
    cooldown: float = 0.0
    current_cooldown: float = 0.0
    unlock_level: int = 1
    unlocked: bool = True


@dataclass
class Equipment:
    id: str
    name: str
    type: EquipmentType
    description: str
    stats_bonus: Stats = field(default_factory=Stats)
    required_level: int = 1
    rarity: str = "common"
    value: int = 100
    equipped: bool = False


@dataclass
class Inventory:
    items: List[Any] = field(default_factory=list)
    max_slots: int = 20
    
    def add_item(self, item: Any) -> bool:
        if len(self.items) < self.max_slots:
            self.items.append(item)
            return True
        return False
    
    def remove_item(self, item: Any) -> bool:
        if item in self.items:
            self.items.remove(item)
            return True
        return False
    
    def get_equipment(self) -> List[Equipment]:
        return [item for item in self.items if isinstance(item, Equipment)]


@dataclass
class Hero:
    id: str
    name: str
    level: int = 1
    exp: int = 0
    exp_to_next: int = 100
    stats: Stats = field(default_factory=Stats)
    current_hp: int = 100
    current_mp: int = 50
    skills: List[Skill] = field(default_factory=list)
    inventory: Inventory = field(default_factory=Inventory)
    equipped_weapon: Optional[Equipment] = None
    equipped_armor: Optional[Equipment] = None
    equipped_accessory: Optional[Equipment] = None
    
    @property
    def total_stats(self) -> Stats:
        total = Stats(
            strength=self.stats.strength,
            agility=self.stats.agility,
            intelligence=self.stats.intelligence,
            vitality=self.stats.vitality,
            luck=self.stats.luck
        )
        
        if self.equipped_weapon:
            total.strength += self.equipped_weapon.stats_bonus.strength
            total.agility += self.equipped_weapon.stats_bonus.agility
            total.intelligence += self.equipped_weapon.stats_bonus.intelligence
            total.vitality += self.equipped_weapon.stats_bonus.vitality
            total.luck += self.equipped_weapon.stats_bonus.luck
        
        if self.equipped_armor:
            total.strength += self.equipped_armor.stats_bonus.strength
            total.agility += self.equipped_armor.stats_bonus.agility
            total.intelligence += self.equipped_armor.stats_bonus.intelligence
            total.vitality += self.equipped_armor.stats_bonus.vitality
            total.luck += self.equipped_armor.stats_bonus.luck
        
        if self.equipped_accessory:
            total.strength += self.equipped_accessory.stats_bonus.strength
            total.agility += self.equipped_accessory.stats_bonus.agility
            total.intelligence += self.equipped_accessory.stats_bonus.intelligence
            total.vitality += self.equipped_accessory.stats_bonus.vitality
            total.luck += self.equipped_accessory.stats_bonus.luck
        
        return total
    
    def add_exp(self, exp: int) -> bool:
        self.exp += exp
        if self.exp >= self.exp_to_next:
            self.level_up()
            return True
        return False
    
    def level_up(self):
        self.level += 1
        self.exp -= self.exp_to_next
        self.exp_to_next = int(self.exp_to_next * 1.5)
        
        self.stats.strength += 2
        self.stats.agility += 1
        self.stats.intelligence += 1
        self.stats.vitality += 2
        self.stats.luck += 1
        
        self.current_hp = self.total_stats.max_hp
        self.current_mp = self.total_stats.max_mp
        
        for skill in self.skills:
            if skill.unlock_level <= self.level:
                skill.unlocked = True
    
    def equip_item(self, equipment: Equipment) -> bool:
        if equipment.required_level > self.level:
            return False
        
        if equipment.type == EquipmentType.WEAPON:
            if self.equipped_weapon:
                self.equipped_weapon.equipped = False
            self.equipped_weapon = equipment
        elif equipment.type == EquipmentType.ARMOR:
            if self.equipped_armor:
                self.equipped_armor.equipped = False
            self.equipped_armor = equipment
        elif equipment.type == EquipmentType.ACCESSORY:
            if self.equipped_accessory:
                self.equipped_accessory.equipped = False
            self.equipped_accessory = equipment
        else:
            return False
        
        equipment.equipped = True
        return True
    
    def take_damage(self, damage: int) -> int:
        actual_damage = max(1, damage - self.total_stats.defense // 2)
        self.current_hp = max(0, self.current_hp - actual_damage)
        return actual_damage
    
    def heal(self, amount: int) -> int:
        max_hp = self.total_stats.max_hp
        actual_heal = min(amount, max_hp - self.current_hp)
        self.current_hp += actual_heal
        return actual_heal
    
    def restore_mp(self, amount: int) -> int:
        max_mp = self.total_stats.max_mp
        actual_restore = min(amount, max_mp - self.current_mp)
        self.current_mp += actual_restore
        return actual_restore


@dataclass
class NPC:
    id: str
    name: str
    description: str
    dialogues: List[str] = field(default_factory=list)
    has_quest: bool = False
    quest_id: Optional[str] = None
    is_merchant: bool = False
    shop_items: List[Equipment] = field(default_factory=list)
    position: tuple = (0, 0)


@dataclass
class Monster:
    id: str
    name: str
    level: int
    stats: Stats = field(default_factory=Stats)
    current_hp: int = 100
    current_mp: int = 50
    exp_reward: int = 50
    gold_reward: int = 20
    drop_items: List[Equipment] = field(default_factory=list)
    drop_chance: List[float] = field(default_factory=list)
    position: tuple = (0, 0)
    
    def take_damage(self, damage: int) -> int:
        actual_damage = max(1, damage - self.stats.defense // 2)
        self.current_hp = max(0, self.current_hp - actual_damage)
        return actual_damage


@dataclass
class Quest:
    id: str
    name: str
    description: str
    status: QuestStatus = QuestStatus.NOT_STARTED
    objective: str = ""
    current_progress: int = 0
    target_progress: int = 1
    exp_reward: int = 100
    gold_reward: int = 50
    item_reward: Optional[Equipment] = None


@dataclass
class DialogueNode:
    id: str
    text: str
    speaker: str = "NPC"
    is_fullscreen: bool = False
    next_node_id: Optional[str] = None
    choices: List[Dict[str, str]] = field(default_factory=list)


@dataclass
class DialogueTree:
    id: str
    nodes: Dict[str, DialogueNode] = field(default_factory=dict)
    start_node_id: str = "start"
    
    def get_node(self, node_id: str) -> Optional[DialogueNode]:
        return self.nodes.get(node_id)


@dataclass
class Level:
    id: int
    name: str
    description: str
    background_color: tuple = (0, 0, 0)
    monsters: List[Monster] = field(default_factory=list)
    npcs: List[NPC] = field(default_factory=list)
    start_position: tuple = (100, 400)
    exit_position: tuple = (700, 400)
    next_level_id: Optional[int] = None
    is_boss_level: bool = False
    unlocked: bool = False


@dataclass
class Story:
    id: str
    title: str
    content: List[str] = field(default_factory=list)
    is_intro: bool = False
    is_outro: bool = False
    trigger_level: Optional[int] = None
