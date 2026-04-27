import pygame
import sys
from typing import Optional, List, Dict
from config import GameConfig
from models import Hero, Level, Monster, NPC, DialogueTree, DialogueNode, Quest, QuestStatus
from game_data import create_starting_hero, create_levels, create_dialogues, create_quests, create_monsters


class GameState:
    MENU = "menu"
    PLAYING = "playing"
    PAUSED = "paused"
    DIALOGUE = "dialogue"
    BATTLE = "battle"
    INVENTORY = "inventory"
    SHOP = "shop"
    TUTORIAL = "tutorial"
    VICTORY = "victory"
    GAME_OVER = "game_over"


class GameEngine:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((GameConfig.SCREEN_WIDTH, GameConfig.SCREEN_HEIGHT))
        pygame.display.set_caption(GameConfig.TITLE)
        self.clock = pygame.time.Clock()
        self.running = True
        self.state = GameState.MENU
        
        self.hero: Optional[Hero] = None
        self.levels: List[Level] = []
        self.current_level: Optional[Level] = None
        self.current_level_index: int = 0
        
        self.dialogues: Dict[str, DialogueTree] = {}
        self.current_dialogue: Optional[DialogueTree] = None
        self.current_dialogue_node: Optional[DialogueNode] = None
        
        self.quests: Dict[str, Quest] = {}
        self.active_quests: List[str] = []
        
        self.monsters: List[Monster] = []
        self.current_monster: Optional[Monster] = None
        
        self.player_x = 100
        self.player_y = GameConfig.GROUND_Y
        self.player_vx = 0
        self.player_vy = 0
        self.is_jumping = False
        self.facing_right = True
        self.is_attacking = False
        self.attack_timer = 0
        
        self.show_hud = True
        self.show_tutorial = True
        self.tutorial_step = 0
        
        self.level_monsters: List[Monster] = []
        self.level_npcs: List[NPC] = []
        
        self.camera_x = 0
        self.level_width = 1600
        
        self.selected_skill_index = 0
        
    def initialize(self):
        self.hero = create_starting_hero()
        self.levels = create_levels()
        self.dialogues = create_dialogues()
        self.quests = create_quests()
        
        self.current_level = self.levels[0]
        self.current_level_index = 0
        self.player_x = self.current_level.start_position[0]
        self.player_y = self.current_level.start_position[1]
        
        self._spawn_level_entities()
        
        self.state = GameState.TUTORIAL
        self.current_dialogue = self.dialogues["intro"]
        self.current_dialogue_node = self.current_dialogue.get_node(self.current_dialogue.start_node_id)
        
    def _spawn_level_entities(self):
        if not self.current_level:
            return
        
        self.level_monsters = []
        self.level_npcs = []
        
        monsters_data = create_monsters()
        
        for i, monster_template in enumerate(self.current_level.monsters):
            monster = Monster(
                id=f"{monster_template.id}_{i}",
                name=monster_template.name,
                level=monster_template.level,
                stats=monster_template.stats,
                current_hp=monster_template.stats.max_hp,
                current_mp=monster_template.stats.max_mp,
                exp_reward=monster_template.exp_reward,
                gold_reward=monster_template.gold_reward,
                drop_items=monster_template.drop_items,
                drop_chance=monster_template.drop_chance,
                position=(300 + i * 200, GameConfig.GROUND_Y)
            )
            self.level_monsters.append(monster)
        
        for npc in self.current_level.npcs:
            self.level_npcs.append(npc)
    
    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            
            if event.type == pygame.KEYDOWN:
                if self.state == GameState.MENU:
                    if event.key == pygame.K_RETURN:
                        self.initialize()
                
                elif self.state == GameState.PLAYING:
                    if event.key == pygame.K_ESCAPE:
                        self.state = GameState.PAUSED
                    elif event.key == pygame.K_i:
                        self.state = GameState.INVENTORY
                    elif event.key == pygame.K_SPACE:
                        if not self.is_attacking:
                            self.is_attacking = True
                            self.attack_timer = 30
                            self._check_attack_collision()
                    elif event.key == pygame.K_e:
                        self._check_npc_interaction()
                    elif event.key == pygame.K_1:
                        self._use_skill(0)
                    elif event.key == pygame.K_2:
                        self._use_skill(1)
                    elif event.key == pygame.K_3:
                        self._use_skill(2)
                    elif event.key == pygame.K_4:
                        self._use_skill(3)
                    elif event.key == pygame.K_5:
                        self._use_skill(4)
                
                elif self.state == GameState.PAUSED:
                    if event.key == pygame.K_ESCAPE:
                        self.state = GameState.PLAYING
                
                elif self.state == GameState.DIALOGUE or self.state == GameState.TUTORIAL:
                    if event.key == pygame.K_SPACE or event.key == pygame.K_RETURN:
                        self._advance_dialogue()
                
                elif self.state == GameState.BATTLE:
                    if event.key == pygame.K_1:
                        self._battle_attack(0)
                    elif event.key == pygame.K_2:
                        self._battle_attack(1)
                    elif event.key == pygame.K_3:
                        self._battle_attack(2)
                    elif event.key == pygame.K_4:
                        self._battle_attack(3)
                    elif event.key == pygame.K_5:
                        self._battle_attack(4)
                
                elif self.state == GameState.INVENTORY:
                    if event.key == pygame.K_i or event.key == pygame.K_ESCAPE:
                        self.state = GameState.PLAYING
                    elif event.key == pygame.K_UP:
                        self.selected_skill_index = max(0, self.selected_skill_index - 1)
                    elif event.key == pygame.K_DOWN:
                        self.selected_skill_index = min(len(self.hero.skills) - 1, self.selected_skill_index + 1)
                
                elif self.state == GameState.SHOP:
                    if event.key == pygame.K_ESCAPE:
                        self.state = GameState.PLAYING
                    elif event.key == pygame.K_SPACE or event.key == pygame.K_RETURN:
                        self._advance_dialogue()
                
                elif self.state == GameState.VICTORY or self.state == GameState.GAME_OVER:
                    if event.key == pygame.K_RETURN:
                        self.state = GameState.MENU
        
        if self.state == GameState.PLAYING:
            keys = pygame.key.get_pressed()
            self.player_vx = 0
            
            if keys[pygame.K_LEFT] or keys[pygame.K_a]:
                self.player_vx = -GameConfig.PLAYER_SPEED
                self.facing_right = False
            if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
                self.player_vx = GameConfig.PLAYER_SPEED
                self.facing_right = True
            if (keys[pygame.K_UP] or keys[pygame.K_w]) and not self.is_jumping:
                self.player_vy = GameConfig.JUMP_FORCE
                self.is_jumping = True
    
    def _check_attack_collision(self):
        attack_range = 80
        attack_x = self.player_x + (50 if self.facing_right else -attack_range)
        
        monsters_to_remove = []
        for i, monster in enumerate(self.level_monsters):
            monster_x = monster.position[0] - self.camera_x
            
            if abs(attack_x - monster_x) < attack_range and abs(self.player_y - monster.position[1]) < 100:
                damage = self.hero.total_stats.attack
                actual_damage = monster.take_damage(damage)
                
                if monster.current_hp <= 0:
                    monsters_to_remove.append(i)
                    self._monster_defeated(monster)
        
        for i in reversed(monsters_to_remove):
            del self.level_monsters[i]
    
    def _check_npc_interaction(self):
        interaction_range = 100
        
        for npc in self.level_npcs:
            npc_x = npc.position[0] - self.camera_x
            
            if abs(self.player_x - npc_x) < interaction_range and abs(self.player_y - npc.position[1]) < 100:
                if npc.id == "elder":
                    self.current_dialogue = self.dialogues["village_elder"]
                    self.current_dialogue_node = self.current_dialogue.get_node(self.current_dialogue.start_node_id)
                    self.state = GameState.DIALOGUE
                    
                    if "forest_clear" not in self.active_quests:
                        self.active_quests.append("forest_clear")
                        self.quests["forest_clear"].status = QuestStatus.IN_PROGRESS
                
                elif npc.id == "merchant":
                    self.current_dialogue = self.dialogues["merchant"]
                    self.current_dialogue_node = self.current_dialogue.get_node(self.current_dialogue.start_node_id)
                    self.state = GameState.SHOP
                
                elif npc.id == "healer":
                    self.current_dialogue = self.dialogues["healer"]
                    self.current_dialogue_node = self.current_dialogue.get_node(self.current_dialogue.start_node_id)
                    self.state = GameState.DIALOGUE
                    
                    self.hero.current_hp = self.hero.total_stats.max_hp
                    self.hero.current_mp = self.hero.total_stats.max_mp
    
    def _monster_defeated(self, monster: Monster):
        self.hero.add_exp(monster.exp_reward)
        
        if "forest_clear" in self.active_quests:
            quest = self.quests["forest_clear"]
            if quest.status == QuestStatus.IN_PROGRESS:
                quest.current_progress += 1
                if quest.current_progress >= quest.target_progress:
                    quest.status = QuestStatus.COMPLETED
                    self.hero.add_exp(quest.exp_reward)
                    if quest.item_reward:
                        self.hero.inventory.add_item(quest.item_reward)
    
    def _use_skill(self, index: int):
        if not self.hero or index >= len(self.hero.skills):
            return
        
        skill = self.hero.skills[index]
        if not skill.unlocked:
            return
        
        if skill.current_cooldown > 0:
            return
        
        if self.hero.current_mp < skill.mp_cost:
            return
        
        self.hero.current_mp -= skill.mp_cost
        skill.current_cooldown = skill.cooldown
        
        if skill.damage > 0:
            attack_range = 100 + skill.damage // 2
            attack_x = self.player_x + (50 if self.facing_right else -attack_range)
            
            monsters_to_remove = []
            for i, monster in enumerate(self.level_monsters):
                monster_x = monster.position[0] - self.camera_x
                
                if abs(attack_x - monster_x) < attack_range and abs(self.player_y - monster.position[1]) < 100:
                    actual_damage = monster.take_damage(skill.damage)
                    
                    if monster.current_hp <= 0:
                        monsters_to_remove.append(i)
                        self._monster_defeated(monster)
            
            for i in reversed(monsters_to_remove):
                del self.level_monsters[i]
        
        if skill.heal > 0:
            self.hero.heal(skill.heal)
    
    def _battle_attack(self, skill_index: int):
        if not self.hero or not self.current_monster:
            return
        
        if skill_index >= len(self.hero.skills):
            return
        
        skill = self.hero.skills[skill_index]
        if not skill.unlocked:
            return
        
        if skill.current_cooldown > 0:
            return
        
        if self.hero.current_mp < skill.mp_cost:
            return
        
        self.hero.current_mp -= skill.mp_cost
        skill.current_cooldown = skill.cooldown
        
        if skill.damage > 0:
            actual_damage = self.current_monster.take_damage(skill.damage)
            print(f"使用 {skill.name} 造成 {actual_damage} 点伤害！")
        
        if skill.heal > 0:
            heal_amount = self.hero.heal(skill.heal)
            print(f"使用 {skill.name} 恢复 {heal_amount} 点生命值！")
        
        if self.current_monster.current_hp <= 0:
            self._monster_defeated(self.current_monster)
            self.current_monster = None
            self.state = GameState.PLAYING
        else:
            self._monster_attack()
    
    def _monster_attack(self):
        if not self.hero or not self.current_monster:
            return
        
        damage = self.current_monster.stats.attack
        actual_damage = self.hero.take_damage(damage)
        print(f"{self.current_monster.name} 攻击造成 {actual_damage} 点伤害！")
        
        if self.hero.current_hp <= 0:
            self.state = GameState.GAME_OVER
    
    def _advance_dialogue(self):
        if not self.current_dialogue_node:
            self.state = GameState.PLAYING
            return
        
        if self.current_dialogue_node.choices:
            return
        
        if self.current_dialogue_node.next_node_id:
            self.current_dialogue_node = self.current_dialogue.get_node(self.current_dialogue_node.next_node_id)
        else:
            self.current_dialogue_node = None
            self.state = GameState.PLAYING
    
    def update(self):
        if self.state == GameState.PLAYING:
            self.player_x += self.player_vx
            self.player_vy += GameConfig.GRAVITY
            self.player_y += self.player_vy
            
            if self.player_y >= GameConfig.GROUND_Y:
                self.player_y = GameConfig.GROUND_Y
                self.player_vy = 0
                self.is_jumping = False
            
            if self.player_x < 50:
                self.player_x = 50
            if self.player_x > self.level_width - 50:
                self.player_x = self.level_width - 50
            
            if self.is_attacking:
                self.attack_timer -= 1
                if self.attack_timer <= 0:
                    self.is_attacking = False
            
            for skill in self.hero.skills:
                if skill.current_cooldown > 0:
                    skill.current_cooldown -= 1 / GameConfig.FPS
            
            self.camera_x = self.player_x - GameConfig.SCREEN_WIDTH // 2
            self.camera_x = max(0, min(self.camera_x, self.level_width - GameConfig.SCREEN_WIDTH))
            
            if self.current_level and self.current_level.exit_position:
                exit_x = self.current_level.exit_position[0] - self.camera_x
                if abs(self.player_x - exit_x) < 50 and not self.level_monsters:
                    self._go_to_next_level()
        
        elif self.state == GameState.BATTLE:
            for skill in self.hero.skills:
                if skill.current_cooldown > 0:
                    skill.current_cooldown -= 1 / GameConfig.FPS
    
    def _go_to_next_level(self):
        if not self.current_level or not self.current_level.next_level_id:
            if self.current_level and self.current_level.is_boss_level:
                self.current_dialogue = self.dialogues["victory"]
                self.current_dialogue_node = self.current_dialogue.get_node(self.current_dialogue.start_node_id)
                self.state = GameState.DIALOGUE
            return
        
        next_level_id = self.current_level.next_level_id
        for i, level in enumerate(self.levels):
            if level.id == next_level_id:
                self.current_level = level
                self.current_level_index = i
                self.current_level.unlocked = True
                self.player_x = level.start_position[0]
                self.player_y = level.start_position[1]
                self.camera_x = 0
                self._spawn_level_entities()
                break
    
    def render(self):
        if self.current_level:
            self.screen.fill(self.current_level.background_color)
        else:
            self.screen.fill(GameConfig.COLORS["black"])
        
        if self.state == GameState.MENU:
            self._render_menu()
        elif self.state == GameState.PLAYING:
            self._render_game()
        elif self.state == GameState.PAUSED:
            self._render_game()
            self._render_pause_menu()
        elif self.state == GameState.DIALOGUE or self.state == GameState.TUTORIAL:
            self._render_game()
            self._render_dialogue()
        elif self.state == GameState.BATTLE:
            self._render_battle()
        elif self.state == GameState.INVENTORY:
            self._render_inventory()
        elif self.state == GameState.SHOP:
            self._render_shop()
        elif self.state == GameState.VICTORY:
            self._render_victory()
        elif self.state == GameState.GAME_OVER:
            self._render_game_over()
        
        pygame.display.flip()
    
    def _render_menu(self):
        GameConfig.draw_text(self.screen, "勇者传说", GameConfig.SCREEN_WIDTH // 2, 200, 
                              GameConfig.COLORS["yellow"], size=64, align="center")
        
        GameConfig.draw_text(self.screen, "横版闯关冒险", GameConfig.SCREEN_WIDTH // 2, 280, 
                              GameConfig.COLORS["light_gray"], size=32, align="center")
        
        GameConfig.draw_text(self.screen, "按 Enter 开始游戏", GameConfig.SCREEN_WIDTH // 2, 400, 
                              GameConfig.COLORS["white"], size=28, align="center")
        
        GameConfig.draw_text(self.screen, "操作说明：", GameConfig.SCREEN_WIDTH // 2, 480, 
                              GameConfig.COLORS["light_gray"], size=20, align="center")
        GameConfig.draw_text(self.screen, "方向键/WASD - 移动 | 空格 - 攻击 | E - 对话 | I - 背包 | ESC - 暂停", 
                              GameConfig.SCREEN_WIDTH // 2, 510, GameConfig.COLORS["light_gray"], size=16, align="center")
    
    def _render_game(self):
        pygame.draw.rect(self.screen, GameConfig.COLORS["dark_gray"], 
                        (0, GameConfig.GROUND_Y + 40, GameConfig.SCREEN_WIDTH, 100))
        
        for npc in self.level_npcs:
            npc_x = npc.position[0] - self.camera_x
            if 0 <= npc_x <= GameConfig.SCREEN_WIDTH:
                pygame.draw.rect(self.screen, GameConfig.COLORS["blue"], 
                                (npc_x - 20, npc.position[1] - 60, 40, 60))
                GameConfig.draw_text(self.screen, npc.name, npc_x, npc.position[1] - 80, 
                                      GameConfig.COLORS["white"], size=18, align="center")
                
                interaction_range = 100
                npc_screen_x = npc_x
                if abs(self.player_x - npc_screen_x) < interaction_range:
                    GameConfig.draw_text(self.screen, "[E] 对话", npc_x, npc.position[1] - 100, 
                                          GameConfig.COLORS["yellow"], size=14, align="center")
        
        for monster in self.level_monsters:
            monster_x = monster.position[0] - self.camera_x
            if 0 <= monster_x <= GameConfig.SCREEN_WIDTH:
                pygame.draw.rect(self.screen, GameConfig.COLORS["red"], 
                                (monster_x - 25, monster.position[1] - 50, 50, 50))
                
                hp_ratio = monster.current_hp / monster.stats.max_hp
                pygame.draw.rect(self.screen, GameConfig.COLORS["dark_gray"], 
                                (monster_x - 25, monster.position[1] - 70, 50, 8))
                pygame.draw.rect(self.screen, GameConfig.COLORS["hp_red"], 
                                (monster_x - 25, monster.position[1] - 70, 50 * hp_ratio, 8))
                
                GameConfig.draw_text(self.screen, monster.name, monster_x, monster.position[1] - 90, 
                                      GameConfig.COLORS["white"], size=16, align="center")
        
        player_color = GameConfig.COLORS["green"]
        if self.is_attacking:
            player_color = GameConfig.COLORS["yellow"]
        
        pygame.draw.rect(self.screen, player_color, 
                        (self.player_x - 20, self.player_y - 50, 40, 50))
        
        if self.is_attacking:
            sword_x = self.player_x + (30 if self.facing_right else -50)
            pygame.draw.rect(self.screen, GameConfig.COLORS["light_gray"], 
                            (sword_x, self.player_y - 40, 40, 8))
        
        if self.current_level and self.current_level.exit_position:
            exit_x = self.current_level.exit_position[0] - self.camera_x
            if 0 <= exit_x <= GameConfig.SCREEN_WIDTH:
                pygame.draw.rect(self.screen, GameConfig.COLORS["purple"], 
                                (exit_x - 30, GameConfig.GROUND_Y - 60, 60, 80))
                GameConfig.draw_text(self.screen, "出口", exit_x, GameConfig.GROUND_Y - 80, 
                                      GameConfig.COLORS["white"], size=20, align="center")
        
        if self.show_hud:
            self._render_hud()
    
    def _render_hud(self):
        if not self.hero:
            return
        
        total_stats = self.hero.total_stats
        
        hp_ratio = self.hero.current_hp / total_stats.max_hp
        mp_ratio = self.hero.current_mp / total_stats.max_mp
        exp_ratio = self.hero.exp / self.hero.exp_to_next
        
        pygame.draw.rect(self.screen, GameConfig.COLORS["dark_gray"], (15, 15, 210, 30))
        pygame.draw.rect(self.screen, GameConfig.COLORS["hp_red"], (15, 15, 210 * hp_ratio, 30))
        GameConfig.draw_text(self.screen, f"HP: {self.hero.current_hp}/{total_stats.max_hp}", 
                              25, 18, GameConfig.COLORS["white"], size=18)
        
        pygame.draw.rect(self.screen, GameConfig.COLORS["dark_gray"], (15, 50, 210, 25))
        pygame.draw.rect(self.screen, GameConfig.COLORS["mp_blue"], (15, 50, 210 * mp_ratio, 25))
        GameConfig.draw_text(self.screen, f"MP: {self.hero.current_mp}/{total_stats.max_mp}", 
                              25, 52, GameConfig.COLORS["white"], size=16)
        
        pygame.draw.rect(self.screen, GameConfig.COLORS["dark_gray"], (15, 80, 210, 20))
        pygame.draw.rect(self.screen, GameConfig.COLORS["exp_yellow"], (15, 80, 210 * exp_ratio, 20))
        GameConfig.draw_text(self.screen, f"EXP: {self.hero.exp}/{self.hero.exp_to_next}", 
                              25, 82, GameConfig.COLORS["white"], size=14)
        
        GameConfig.draw_text(self.screen, f"等级: {self.hero.level}", 15, 110, 
                              GameConfig.COLORS["yellow"], size=18)
        
        for i, skill in enumerate(self.hero.skills[:5]):
            skill_x = 550 + i * 50
            skill_y = 520
            
            color = GameConfig.COLORS["dark_gray"]
            if skill.unlocked:
                if skill.current_cooldown <= 0 and self.hero.current_mp >= skill.mp_cost:
                    color = GameConfig.COLORS["green"]
                else:
                    color = GameConfig.COLORS["orange"]
            
            pygame.draw.rect(self.screen, color, (skill_x, skill_y, 40, 40))
            GameConfig.draw_text(self.screen, f"{i+1}", skill_x + 15, skill_y + 10, 
                                  GameConfig.COLORS["white"], size=16)
            
            if skill.current_cooldown > 0:
                GameConfig.draw_text(self.screen, f"{skill.current_cooldown:.1f}s", 
                                      skill_x + 5, skill_y + 25, GameConfig.COLORS["white"], size=12)
        
        GameConfig.draw_text(self.screen, "按 I 打开背包", 15, 560, 
                              GameConfig.COLORS["light_gray"], size=14)
    
    def _render_pause_menu(self):
        overlay = pygame.Surface((GameConfig.SCREEN_WIDTH, GameConfig.SCREEN_HEIGHT))
        overlay.set_alpha(128)
        overlay.fill(GameConfig.COLORS["black"])
        self.screen.blit(overlay, (0, 0))
        
        GameConfig.draw_text(self.screen, "游戏暂停", GameConfig.SCREEN_WIDTH // 2, 250, 
                              GameConfig.COLORS["yellow"], size=48, align="center")
        
        GameConfig.draw_text(self.screen, "按 ESC 继续游戏", GameConfig.SCREEN_WIDTH // 2, 350, 
                              GameConfig.COLORS["white"], size=24, align="center")
    
    def _render_dialogue(self):
        if not self.current_dialogue_node:
            return
        
        if self.current_dialogue_node.is_fullscreen:
            overlay = pygame.Surface((GameConfig.SCREEN_WIDTH, GameConfig.SCREEN_HEIGHT))
            overlay.set_alpha(200)
            overlay.fill(GameConfig.COLORS["black"])
            self.screen.blit(overlay, (0, 0))
            
            GameConfig.draw_text(self.screen, self.current_dialogue_node.speaker, 
                                  GameConfig.SCREEN_WIDTH // 2, 150, 
                                  GameConfig.COLORS["yellow"], size=32, align="center")
            
            words = self.current_dialogue_node.text.split("，")
            y = 250
            for word in words:
                GameConfig.draw_text(self.screen, word + ("，" if word != words[-1] else ""), 
                                      GameConfig.SCREEN_WIDTH // 2, y, 
                                      GameConfig.COLORS["white"], size=24, align="center")
                y += 50
            
            GameConfig.draw_text(self.screen, "按空格或回车继续...", 
                                  GameConfig.SCREEN_WIDTH // 2, 500, 
                                  GameConfig.COLORS["light_gray"], size=18, align="center")
        else:
            pygame.draw.rect(self.screen, GameConfig.COLORS["dark_gray"], 
                            (50, 400, GameConfig.SCREEN_WIDTH - 100, 150))
            pygame.draw.rect(self.screen, GameConfig.COLORS["light_gray"], 
                            (50, 400, GameConfig.SCREEN_WIDTH - 100, 150), 2)
            
            GameConfig.draw_text(self.screen, f"【{self.current_dialogue_node.speaker}】", 
                                  70, 410, GameConfig.COLORS["yellow"], size=20)
            
            words = self.current_dialogue_node.text
            max_chars_per_line = 50
            lines = [words[i:i+max_chars_per_line] for i in range(0, len(words), max_chars_per_line)]
            
            y = 440
            for line in lines:
                GameConfig.draw_text(self.screen, line, 70, y, 
                                      GameConfig.COLORS["white"], size=18)
                y += 30
            
            if self.current_dialogue_node.choices:
                for i, choice in enumerate(self.current_dialogue_node.choices):
                    GameConfig.draw_text(self.screen, f"{i+1}. {choice['text']}", 
                                          70, y + i * 30, GameConfig.COLORS["light_gray"], size=16)
            else:
                GameConfig.draw_text(self.screen, "按空格或回车继续...", 
                                      GameConfig.SCREEN_WIDTH - 180, 520, 
                                      GameConfig.COLORS["light_gray"], size=14)
    
    def _render_battle(self):
        if not self.hero or not self.current_monster:
            return
        
        self.screen.fill((50, 30, 30))
        
        pygame.draw.rect(self.screen, GameConfig.COLORS["green"], 
                        (100, 300, 80, 100))
        GameConfig.draw_text(self.screen, self.hero.name, 140, 270, 
                              GameConfig.COLORS["white"], size=20, align="center")
        
        total_stats = self.hero.total_stats
        hp_ratio = self.hero.current_hp / total_stats.max_hp
        pygame.draw.rect(self.screen, GameConfig.COLORS["dark_gray"], (80, 240, 120, 20))
        pygame.draw.rect(self.screen, GameConfig.COLORS["hp_red"], (80, 240, 120 * hp_ratio, 20))
        GameConfig.draw_text(self.screen, f"HP: {self.hero.current_hp}/{total_stats.max_hp}", 
                              140, 220, GameConfig.COLORS["white"], size=14, align="center")
        
        pygame.draw.rect(self.screen, GameConfig.COLORS["red"], 
                        (600, 200, 100, 120))
        GameConfig.draw_text(self.screen, self.current_monster.name, 650, 170, 
                              GameConfig.COLORS["white"], size=20, align="center")
        
        monster_hp_ratio = self.current_monster.current_hp / self.current_monster.stats.max_hp
        pygame.draw.rect(self.screen, GameConfig.COLORS["dark_gray"], (580, 140, 140, 20))
        pygame.draw.rect(self.screen, GameConfig.COLORS["hp_red"], (580, 140, 140 * monster_hp_ratio, 20))
        GameConfig.draw_text(self.screen, f"HP: {self.current_monster.current_hp}/{self.current_monster.stats.max_hp}", 
                              650, 120, GameConfig.COLORS["white"], size=14, align="center")
        
        GameConfig.draw_text(self.screen, "选择技能：", 300, 450, 
                              GameConfig.COLORS["yellow"], size=24)
        
        for i, skill in enumerate(self.hero.skills[:5]):
            skill_x = 200 + i * 100
            skill_y = 490
            
            color = GameConfig.COLORS["dark_gray"]
            if skill.unlocked:
                if skill.current_cooldown <= 0 and self.hero.current_mp >= skill.mp_cost:
                    color = GameConfig.COLORS["green"]
                else:
                    color = GameConfig.COLORS["orange"]
            
            pygame.draw.rect(self.screen, color, (skill_x, skill_y, 80, 60))
            GameConfig.draw_text(self.screen, f"[{i+1}]", skill_x + 30, skill_y + 10, 
                                  GameConfig.COLORS["white"], size=16)
            GameConfig.draw_text(self.screen, skill.name[:4], skill_x + 10, skill_y + 35, 
                                  GameConfig.COLORS["white"], size=14)
            
            if skill.mp_cost > 0:
                GameConfig.draw_text(self.screen, f"MP:{skill.mp_cost}", 
                                      skill_x + 10, skill_y + 55, 
                                      GameConfig.COLORS["light_gray"], size=10)
    
    def _render_inventory(self):
        if not self.hero:
            return
        
        overlay = pygame.Surface((GameConfig.SCREEN_WIDTH, GameConfig.SCREEN_HEIGHT))
        overlay.set_alpha(200)
        overlay.fill(GameConfig.COLORS["black"])
        self.screen.blit(overlay, (0, 0))
        
        pygame.draw.rect(self.screen, GameConfig.COLORS["dark_gray"], 
                        (50, 50, 700, 500))
        pygame.draw.rect(self.screen, GameConfig.COLORS["light_gray"], 
                        (50, 50, 700, 500), 2)
        
        GameConfig.draw_text(self.screen, "背包", 400, 70, 
                              GameConfig.COLORS["yellow"], size=32, align="center")
        
        GameConfig.draw_text(self.screen, "【英雄属性】", 80, 110, 
                              GameConfig.COLORS["white"], size=20)
        
        total_stats = self.hero.total_stats
        GameConfig.draw_text(self.screen, f"等级: {self.hero.level}", 80, 140, 
                              GameConfig.COLORS["light_gray"], size=16)
        GameConfig.draw_text(self.screen, f"力量: {total_stats.strength}", 80, 165, 
                              GameConfig.COLORS["light_gray"], size=16)
        GameConfig.draw_text(self.screen, f"敏捷: {total_stats.agility}", 80, 190, 
                              GameConfig.COLORS["light_gray"], size=16)
        GameConfig.draw_text(self.screen, f"智力: {total_stats.intelligence}", 80, 215, 
                              GameConfig.COLORS["light_gray"], size=16)
        GameConfig.draw_text(self.screen, f"体质: {total_stats.vitality}", 80, 240, 
                              GameConfig.COLORS["light_gray"], size=16)
        GameConfig.draw_text(self.screen, f"幸运: {total_stats.luck}", 80, 265, 
                              GameConfig.COLORS["light_gray"], size=16)
        
        GameConfig.draw_text(self.screen, "【已装备】", 300, 110, 
                              GameConfig.COLORS["white"], size=20)
        
        weapon_name = self.hero.equipped_weapon.name if self.hero.equipped_weapon else "无"
        armor_name = self.hero.equipped_armor.name if self.hero.equipped_armor else "无"
        accessory_name = self.hero.equipped_accessory.name if self.hero.equipped_accessory else "无"
        
        GameConfig.draw_text(self.screen, f"武器: {weapon_name}", 300, 140, 
                              GameConfig.COLORS["light_gray"], size=16)
        GameConfig.draw_text(self.screen, f"护甲: {armor_name}", 300, 165, 
                              GameConfig.COLORS["light_gray"], size=16)
        GameConfig.draw_text(self.screen, f"饰品: {accessory_name}", 300, 190, 
                              GameConfig.COLORS["light_gray"], size=16)
        
        GameConfig.draw_text(self.screen, "【技能列表】", 80, 310, 
                              GameConfig.COLORS["white"], size=20)
        
        for i, skill in enumerate(self.hero.skills):
            y = 340 + i * 45
            color = GameConfig.COLORS["green"] if skill.unlocked else GameConfig.COLORS["dark_gray"]
            
            pygame.draw.rect(self.screen, color, (80, y, 600, 40))
            
            status = "已解锁" if skill.unlocked else f"等级 {skill.unlock_level} 解锁"
            GameConfig.draw_text(self.screen, f"{skill.name} - {skill.description}", 
                                  90, y + 5, GameConfig.COLORS["white"], size=14)
            GameConfig.draw_text(self.screen, f"消耗MP: {skill.mp_cost} | {status}", 
                                  90, y + 22, GameConfig.COLORS["light_gray"], size=12)
        
        GameConfig.draw_text(self.screen, "按 I 或 ESC 关闭背包", 300, 530, 
                              GameConfig.COLORS["light_gray"], size=16, align="center")
    
    def _render_shop(self):
        if not self.hero or not self.current_dialogue_node:
            return
        
        overlay = pygame.Surface((GameConfig.SCREEN_WIDTH, GameConfig.SCREEN_HEIGHT))
        overlay.set_alpha(200)
        overlay.fill(GameConfig.COLORS["black"])
        self.screen.blit(overlay, (0, 0))
        
        pygame.draw.rect(self.screen, GameConfig.COLORS["dark_gray"], 
                        (100, 80, 600, 440))
        pygame.draw.rect(self.screen, GameConfig.COLORS["light_gray"], 
                        (100, 80, 600, 440), 2)
        
        GameConfig.draw_text(self.screen, "商店", 400, 110, 
                              GameConfig.COLORS["yellow"], size=32, align="center")
        
        GameConfig.draw_text(self.screen, "选择要购买的物品：", 130, 160, 
                              GameConfig.COLORS["white"], size=20)
        
        items = [
            ("钢剑", 200, "增加10点力量"),
            ("锁子甲", 180, "增加8点体质"),
            ("幸运戒指", 150, "增加10点幸运")
        ]
        
        for i, (name, price, desc) in enumerate(items):
            y = 210 + i * 80
            pygame.draw.rect(self.screen, GameConfig.COLORS["dark_gray"], 
                            (130, y, 540, 70))
            pygame.draw.rect(self.screen, GameConfig.COLORS["orange"], 
                            (130, y, 540, 70), 2)
            
            GameConfig.draw_text(self.screen, f"{i+1}. {name}", 150, y + 15, 
                                  GameConfig.COLORS["white"], size=18)
            GameConfig.draw_text(self.screen, f"价格: {price} 金币", 150, y + 40, 
                                  GameConfig.COLORS["yellow"], size=14)
            GameConfig.draw_text(self.screen, desc, 350, y + 40, 
                                  GameConfig.COLORS["light_gray"], size=14)
        
        GameConfig.draw_text(self.screen, "按对应数字键购买，或按 ESC 离开", 300, 500, 
                              GameConfig.COLORS["light_gray"], size=16, align="center")
    
    def _render_victory(self):
        self.screen.fill((50, 80, 50))
        
        GameConfig.draw_text(self.screen, "恭喜！", GameConfig.SCREEN_WIDTH // 2, 200, 
                              GameConfig.COLORS["yellow"], size=64, align="center")
        
        GameConfig.draw_text(self.screen, "你击败了龙领主，拯救了整个王国！", 
                              GameConfig.SCREEN_WIDTH // 2, 300, 
                              GameConfig.COLORS["white"], size=28, align="center")
        
        GameConfig.draw_text(self.screen, "你成为了传说中的勇者！", 
                              GameConfig.SCREEN_WIDTH // 2, 350, 
                              GameConfig.COLORS["light_gray"], size=24, align="center")
        
        if self.hero:
            GameConfig.draw_text(self.screen, f"最终等级: {self.hero.level}", 
                                  GameConfig.SCREEN_WIDTH // 2, 420, 
                                  GameConfig.COLORS["yellow"], size=20, align="center")
        
        GameConfig.draw_text(self.screen, "按 Enter 返回主菜单", 
                              GameConfig.SCREEN_WIDTH // 2, 500, 
                              GameConfig.COLORS["white"], size=20, align="center")
    
    def _render_game_over(self):
        self.screen.fill((80, 20, 20))
        
        GameConfig.draw_text(self.screen, "游戏结束", GameConfig.SCREEN_WIDTH // 2, 200, 
                              GameConfig.COLORS["red"], size=64, align="center")
        
        GameConfig.draw_text(self.screen, "勇者倒下了...", 
                              GameConfig.SCREEN_WIDTH // 2, 320, 
                              GameConfig.COLORS["white"], size=28, align="center")
        
        if self.hero:
            GameConfig.draw_text(self.screen, f"最终等级: {self.hero.level}", 
                                  GameConfig.SCREEN_WIDTH // 2, 400, 
                                  GameConfig.COLORS["light_gray"], size=20, align="center")
        
        GameConfig.draw_text(self.screen, "按 Enter 返回主菜单", 
                              GameConfig.SCREEN_WIDTH // 2, 480, 
                              GameConfig.COLORS["white"], size=20, align="center")
    
    def run(self):
        while self.running:
            self.handle_events()
            self.update()
            self.render()
            self.clock.tick(GameConfig.FPS)
        
        pygame.quit()
        sys.exit()


def main():
    game = GameEngine()
    game.run()


if __name__ == "__main__":
    main()
