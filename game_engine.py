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
        import ctypes

        pygame.init()
        pygame.font.init()

        try:
            self.screen = pygame.display.set_mode((GameConfig.SCREEN_WIDTH, GameConfig.SCREEN_HEIGHT), pygame.RESIZABLE)
            pygame.display.set_caption(GameConfig.TITLE)
            pygame.key.set_repeat(100, 50)

            sfwnd = pygame.display.get_wm_info()['window']
            user32 = ctypes.windll.user32
            user32.SetForegroundWindow(sfwnd)
            user32.SetActiveWindow(sfwnd)
            pygame.event.set_grab(True)
        except Exception as e:
            print(f"创建游戏窗口失败: {e}")
            raise
        
        self.clock = pygame.time.Clock()
        self.running = True
        self.state = GameState.MENU
        
        self.debug_mode = False
        self.frame_count = 0
        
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
        
        self.level_monsters: List[Monster] = []
        self.level_npcs: List[NPC] = []
        
        self.camera_x = 0
        self.level_width = 1600
        
        self.selected_skill_index = 0
        
        self._font_cache: Dict[int, pygame.font.Font] = {}
        
    def _get_font(self, size: int = 24) -> pygame.font.Font:
        if size in self._font_cache:
            return self._font_cache[size]
        
        font_paths = [
            "C:/Windows/Fonts/simhei.ttf",
            "C:/Windows/Fonts/msyh.ttc",
            "C:/Windows/Fonts/simsun.ttc",
        ]
        
        import os
        for font_path in font_paths:
            if os.path.exists(font_path):
                try:
                    font = pygame.font.Font(font_path, size)
                    self._font_cache[size] = font
                    return font
                except Exception:
                    continue
        
        font = pygame.font.SysFont(None, size)
        self._font_cache[size] = font
        return font
    
    def _draw_text(self, surface: pygame.Surface, text: str, x: int, y: int, 
                   color: tuple = None, size: int = 24, align: str = "left"):
        if color is None:
            color = GameConfig.COLORS["white"]
        
        try:
            font = self._get_font(size)
            text_surface = font.render(str(text), True, color)
            text_rect = text_surface.get_rect()
            
            if align == "center":
                text_rect.center = (x, y)
            elif align == "right":
                text_rect.right = x
                text_rect.top = y
            else:
                text_rect.topleft = (x, y)
            
            surface.blit(text_surface, text_rect)
            return text_rect
        except Exception as e:
            print(f"渲染文字失败: {e}")
            return None
    
    def initialize(self):
        try:
            print("正在初始化游戏...")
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
            self.current_dialogue_node = self.current_dialogue.get_node(
                self.current_dialogue.start_node_id
            )
            print("游戏初始化完成，开始新手引导")
        except Exception as e:
            print(f"初始化游戏失败: {e}")
            import traceback
            traceback.print_exc()
            self.state = GameState.MENU
    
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
        
        print(f"关卡 {self.current_level.name} 已加载: {len(self.level_monsters)} 个怪物, {len(self.level_npcs)} 个NPC")

    def _ensure_window_focus(self):
        try:
            sfwnd = pygame.display.get_wm_info()['window']
            user32 = ctypes.windll.user32
            user32.SetForegroundWindow(sfwnd)
            user32.SetActiveWindow(sfwnd)
        except:
            pass

    def _wait_for_user_focus(self):
        print("等待用户点击窗口以激活...")
        sys.stdout.flush()

        waiting = True
        while waiting and self.running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                    waiting = False
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    print("检测到鼠标点击，正在激活窗口...")
                    sys.stdout.flush()
                    self._ensure_window_focus()
                    waiting = False
                elif event.type == pygame.KEYDOWN:
                    print("检测到按键，正在激活窗口...")
                    sys.stdout.flush()
                    self._ensure_window_focus()
                    waiting = False
                elif event.type == pygame.ACTIVEEVENT:
                    if event.gain == 1:
                        print("窗口已激活！")
                        sys.stdout.flush()
                        waiting = False

            pygame.display.flip()

        pygame.event.clear()
        print("开始游戏主循环...")
        sys.stdout.flush()

    def handle_events(self):
        try:
            event_count = 0
            for event in pygame.event.get():
                event_count += 1
                if event.type == pygame.QUIT:
                    self.running = False
                    return

                if event.type == pygame.KEYDOWN:
                    if self.debug_mode:
                        print(f"按键按下: {pygame.key.name(event.key)} (状态: {self.state})")

                    if self.state == GameState.MENU:
                        self._handle_menu_input(event.key)

                    elif self.state == GameState.PLAYING:
                        self._handle_playing_input(event.key)

                    elif self.state == GameState.PAUSED:
                        self._handle_paused_input(event.key)

                    elif self.state == GameState.TUTORIAL or self.state == GameState.DIALOGUE:
                        self._handle_dialogue_input(event.key)

                    elif self.state == GameState.INVENTORY:
                        self._handle_inventory_input(event.key)

                    elif self.state == GameState.SHOP:
                        self._handle_shop_input(event.key)

                    elif self.state == GameState.VICTORY or self.state == GameState.GAME_OVER:
                        self._handle_end_input(event.key)

            self._handle_keyboard_poll()

            if self.state == GameState.PLAYING:
                self._handle_continuous_input()
            elif self.state == GameState.TUTORIAL or self.state == GameState.DIALOGUE:
                self._handle_continuous_input()

        except Exception as e:
            print(f"事件处理错误: {e}")
            import traceback
            traceback.print_exc()

    def _handle_keyboard_poll(self):
        pygame.event.pump()
        keys = pygame.key.get_pressed()
        if keys[pygame.K_RETURN] and self.state == GameState.MENU:
            print("键盘轮询检测到 ENTER (菜单状态)")
            self.initialize()
        if keys[pygame.K_SPACE] or keys[pygame.K_RETURN]:
            if self.state == GameState.TUTORIAL or self.state == GameState.DIALOGUE:
                print("键盘轮询检测到空格/回车 (对话状态)")
                self._advance_dialogue()
            elif self.state == GameState.PLAYING:
                if not self.is_attacking:
                    print("键盘轮询检测到空格 (攻击)")
                    self.is_attacking = True
                    self.attack_timer = 30
                    self._check_attack_collision()
        if keys[pygame.K_ESCAPE]:
            if self.state == GameState.PLAYING:
                print("键盘轮询检测到 ESC (暂停)")
                self.state = GameState.PAUSED
            elif self.state == GameState.PAUSED:
                print("键盘轮询检测到 ESC (继续)")
                self.state = GameState.PLAYING
        if keys[pygame.K_i] and self.state == GameState.PLAYING:
            print("键盘轮询检测到 I (背包)")
            self.state = GameState.INVENTORY
        if keys[pygame.K_e] and self.state == GameState.PLAYING:
            print("键盘轮询检测到 E (对话)")
            self._check_npc_interaction()
        if keys[pygame.K_F3]:
            self.debug_mode = not self.debug_mode
            print(f"键盘轮询检测到 F3 - 调试模式: {self.debug_mode}")
        if self.state == GameState.PLAYING:
            if keys[pygame.K_1]:
                print("键盘轮询检测到 1 (技能)")
                self._use_skill(0)
            if keys[pygame.K_2]:
                print("键盘轮询检测到 2 (技能)")
                self._use_skill(1)
            if keys[pygame.K_3]:
                print("键盘轮询检测到 3 (技能)")
                self._use_skill(2)
            if keys[pygame.K_4]:
                print("键盘轮询检测到 4 (技能)")
                self._use_skill(3)
            if keys[pygame.K_5]:
                print("键盘轮询检测到 5 (技能)")
                self._use_skill(4)
    
    def _handle_menu_input(self, key):
        if key == pygame.K_RETURN:
            print("开始游戏...")
            self.initialize()
    
    def _handle_playing_input(self, key):
        if key == pygame.K_ESCAPE:
            print("暂停游戏")
            self.state = GameState.PAUSED
        
        elif key == pygame.K_i:
            print("打开背包")
            self.state = GameState.INVENTORY
        
        elif key == pygame.K_SPACE:
            if not self.is_attacking:
                self.is_attacking = True
                self.attack_timer = 30
                self._check_attack_collision()
                if self.debug_mode:
                    print("玩家攻击")
        
        elif key == pygame.K_e:
            self._check_npc_interaction()
        
        elif key == pygame.K_F3:
            self.debug_mode = not self.debug_mode
            print(f"调试模式: {self.debug_mode}")
        
        elif key == pygame.K_1:
            self._use_skill(0)
        elif key == pygame.K_2:
            self._use_skill(1)
        elif key == pygame.K_3:
            self._use_skill(2)
        elif key == pygame.K_4:
            self._use_skill(3)
        elif key == pygame.K_5:
            self._use_skill(4)
    
    def _handle_paused_input(self, key):
        if key == pygame.K_ESCAPE:
            print("继续游戏")
            self.state = GameState.PLAYING
    
    def _handle_dialogue_input(self, key):
        if key == pygame.K_SPACE or key == pygame.K_RETURN:
            if self.debug_mode:
                print(f"推进对话 (当前节点: {self.current_dialogue_node})")
            self._advance_dialogue()
    
    def _handle_inventory_input(self, key):
        if key == pygame.K_i or key == pygame.K_ESCAPE:
            print("关闭背包")
            self.state = GameState.PLAYING
        
        elif key == pygame.K_UP:
            if self.hero:
                self.selected_skill_index = max(0, self.selected_skill_index - 1)
        
        elif key == pygame.K_DOWN:
            if self.hero:
                self.selected_skill_index = min(
                    len(self.hero.skills) - 1, 
                    self.selected_skill_index + 1
                )
    
    def _handle_shop_input(self, key):
        if key == pygame.K_ESCAPE:
            print("关闭商店")
            self.state = GameState.PLAYING
        
        elif key == pygame.K_SPACE or key == pygame.K_RETURN:
            self._advance_dialogue()
    
    def _handle_end_input(self, key):
        if key == pygame.K_RETURN:
            print("返回主菜单")
            self.state = GameState.MENU
            self.hero = None
            self.current_level = None
            self.level_monsters = []
            self.level_npcs = []
    
    def _handle_continuous_input(self):
        try:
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
                if self.debug_mode:
                    print("玩家跳跃")
                    
        except Exception as e:
            print(f"持续输入处理错误: {e}")
    
    def _advance_dialogue(self):
        try:
            if not self.current_dialogue_node:
                print("对话节点为空，切换到游戏状态")
                self.state = GameState.PLAYING
                return
            
            if self.current_dialogue_node.choices:
                return
            
            if self.current_dialogue_node.next_node_id:
                next_node = self.current_dialogue.get_node(
                    self.current_dialogue_node.next_node_id
                )
                if next_node:
                    self.current_dialogue_node = next_node
                    if self.debug_mode:
                        print(f"对话推进到: {next_node.id}")
                else:
                    print(f"找不到下一个对话节点: {self.current_dialogue_node.next_node_id}")
                    self._end_dialogue()
            else:
                print("对话结束")
                self._end_dialogue()
                
        except Exception as e:
            print(f"推进对话错误: {e}")
            import traceback
            traceback.print_exc()
            self._end_dialogue()
    
    def _end_dialogue(self):
        self.current_dialogue_node = None
        self.current_dialogue = None
        self.state = GameState.PLAYING
        self._handle_continuous_input()
        print("对话结束，切换到游戏状态")
    
    def _check_attack_collision(self):
        try:
            attack_range = 80
            attack_x = self.player_x + (50 if self.facing_right else -attack_range)
            
            monsters_to_remove = []
            for i, monster in enumerate(self.level_monsters):
                monster_x = monster.position[0] - self.camera_x
                
                if (abs(attack_x - monster_x) < attack_range and 
                    abs(self.player_y - monster.position[1]) < 100):
                    
                    if not self.hero:
                        continue
                    
                    damage = self.hero.total_stats.attack
                    actual_damage = monster.take_damage(damage)
                    
                    if self.debug_mode:
                        print(f"攻击 {monster.name}，造成 {actual_damage} 点伤害")
                    
                    if monster.current_hp <= 0:
                        monsters_to_remove.append(i)
                        self._monster_defeated(monster)
            
            for i in reversed(monsters_to_remove):
                del self.level_monsters[i]
                
        except Exception as e:
            print(f"攻击碰撞检测错误: {e}")
    
    def _check_npc_interaction(self):
        try:
            interaction_range = 100
            
            for npc in self.level_npcs:
                npc_x = npc.position[0] - self.camera_x
                
                if (abs(self.player_x - npc_x) < interaction_range and 
                    abs(self.player_y - npc.position[1]) < 100):
                    
                    print(f"与 {npc.name} 交互")
                    
                    if npc.id == "elder":
                        if "elder" in self.dialogues:
                            self.current_dialogue = self.dialogues["village_elder"]
                            self.current_dialogue_node = self.current_dialogue.get_node(
                                self.current_dialogue.start_node_id
                            )
                            self.state = GameState.DIALOGUE
                            
                            if "forest_clear" not in self.active_quests:
                                self.active_quests.append("forest_clear")
                                if "forest_clear" in self.quests:
                                    self.quests["forest_clear"].status = QuestStatus.IN_PROGRESS
                                    print("接受任务: 清除森林")
                    
                    elif npc.id == "merchant":
                        self.current_dialogue = self.dialogues["merchant"]
                        self.current_dialogue_node = self.current_dialogue.get_node(
                            self.current_dialogue.start_node_id
                        )
                        self.state = GameState.SHOP
                    
                    elif npc.id == "healer":
                        self.current_dialogue = self.dialogues["healer"]
                        self.current_dialogue_node = self.current_dialogue.get_node(
                            self.current_dialogue.start_node_id
                        )
                        self.state = GameState.DIALOGUE
                        
                        if self.hero:
                            self.hero.current_hp = self.hero.total_stats.max_hp
                            self.hero.current_mp = self.hero.total_stats.max_mp
                            print("HP和MP已完全恢复")
                            
        except Exception as e:
            print(f"NPC交互错误: {e}")
            import traceback
            traceback.print_exc()
    
    def _monster_defeated(self, monster: Monster):
        try:
            if not self.hero:
                return
            
            print(f"击败了 {monster.name}，获得 {monster.exp_reward} 经验值")
            self.hero.add_exp(monster.exp_reward)
            
            if "forest_clear" in self.active_quests:
                if "forest_clear" in self.quests:
                    quest = self.quests["forest_clear"]
                    if quest.status == QuestStatus.IN_PROGRESS:
                        quest.current_progress += 1
                        print(f"任务进度: {quest.current_progress}/{quest.target_progress}")
                        
                        if quest.current_progress >= quest.target_progress:
                            quest.status = QuestStatus.COMPLETED
                            self.hero.add_exp(quest.exp_reward)
                            print("任务完成: 清除森林！")
                            
                            if quest.item_reward:
                                self.hero.inventory.add_item(quest.item_reward)
                                print(f"获得奖励: {quest.item_reward.name}")
                                
        except Exception as e:
            print(f"怪物击败处理错误: {e}")
    
    def _use_skill(self, index: int):
        try:
            if not self.hero or index >= len(self.hero.skills):
                return
            
            skill = self.hero.skills[index]
            
            if not skill.unlocked:
                print(f"技能 {skill.name} 未解锁 (需要等级 {skill.unlock_level})")
                return
            
            if skill.current_cooldown > 0:
                print(f"技能 {skill.name} 冷却中: {skill.current_cooldown:.1f}秒")
                return
            
            if self.hero.current_mp < skill.mp_cost:
                print(f"MP不足，需要 {skill.mp_cost} MP")
                return
            
            self.hero.current_mp -= skill.mp_cost
            skill.current_cooldown = skill.cooldown
            
            print(f"使用技能: {skill.name}")
            
            if skill.damage > 0:
                attack_range = 100 + skill.damage // 2
                attack_x = self.player_x + (50 if self.facing_right else -attack_range)
                
                monsters_to_remove = []
                for i, monster in enumerate(self.level_monsters):
                    monster_x = monster.position[0] - self.camera_x
                    
                    if (abs(attack_x - monster_x) < attack_range and 
                        abs(self.player_y - monster.position[1]) < 100):
                        
                        actual_damage = monster.take_damage(skill.damage)
                        print(f"技能 {skill.name} 对 {monster.name} 造成 {actual_damage} 点伤害")
                        
                        if monster.current_hp <= 0:
                            monsters_to_remove.append(i)
                            self._monster_defeated(monster)
                
                for i in reversed(monsters_to_remove):
                    del self.level_monsters[i]
            
            if skill.heal > 0:
                heal_amount = self.hero.heal(skill.heal)
                print(f"技能 {skill.name} 恢复了 {heal_amount} 点生命值")
                
        except Exception as e:
            print(f"使用技能错误: {e}")
    
    def update(self):
        try:
            self.frame_count += 1
            
            if self.state == GameState.PLAYING:
                self._update_player()
                self._update_skills()
                self._update_camera()
                self._check_level_exit()
                
        except Exception as e:
            print(f"更新错误: {e}")
            import traceback
            traceback.print_exc()
    
    def _update_player(self):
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
    
    def _update_skills(self):
        if not self.hero:
            return
        
        for skill in self.hero.skills:
            if skill.current_cooldown > 0:
                skill.current_cooldown -= 1 / GameConfig.FPS
                if skill.current_cooldown < 0:
                    skill.current_cooldown = 0
    
    def _update_camera(self):
        target_camera_x = self.player_x - GameConfig.SCREEN_WIDTH // 2
        self.camera_x = max(0, min(target_camera_x, self.level_width - GameConfig.SCREEN_WIDTH))
    
    def _check_level_exit(self):
        if not self.current_level or not self.current_level.exit_position:
            return
        
        if len(self.level_monsters) > 0:
            return
        
        exit_x = self.current_level.exit_position[0] - self.camera_x
        
        if abs(self.player_x - exit_x) < 50:
            print("到达关卡出口")
            self._go_to_next_level()
    
    def _go_to_next_level(self):
        if not self.current_level:
            return
        
        if self.current_level.is_boss_level:
            print("恭喜！你击败了最终Boss！")
            if "victory" in self.dialogues:
                self.current_dialogue = self.dialogues["victory"]
                self.current_dialogue_node = self.current_dialogue.get_node(
                    self.current_dialogue.start_node_id
                )
                self.state = GameState.DIALOGUE
            else:
                self.state = GameState.VICTORY
            return
        
        if not self.current_level.next_level_id:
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
                print(f"进入关卡: {level.name}")
                break
    
    def render(self):
        try:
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
            elif self.state == GameState.TUTORIAL or self.state == GameState.DIALOGUE:
                self._render_game()
                self._render_dialogue()
            elif self.state == GameState.INVENTORY:
                self._render_inventory()
            elif self.state == GameState.SHOP:
                self._render_shop()
            elif self.state == GameState.VICTORY:
                self._render_victory()
            elif self.state == GameState.GAME_OVER:
                self._render_game_over()
            
            if self.debug_mode:
                self._render_debug_info()
            
            pygame.display.flip()
            
        except Exception as e:
            print(f"渲染错误: {e}")
            import traceback
            traceback.print_exc()
    
    def _render_menu(self):
        self._draw_text(self.screen, "勇者传说", 
                        GameConfig.SCREEN_WIDTH // 2, 200,
                        GameConfig.COLORS["yellow"], 64, "center")
        
        self._draw_text(self.screen, "横版闯关冒险", 
                        GameConfig.SCREEN_WIDTH // 2, 280,
                        GameConfig.COLORS["light_gray"], 32, "center")
        
        self._draw_text(self.screen, "按 Enter 开始游戏", 
                        GameConfig.SCREEN_WIDTH // 2, 400,
                        GameConfig.COLORS["white"], 28, "center")
        
        self._draw_text(self.screen, "操作说明：", 
                        GameConfig.SCREEN_WIDTH // 2, 480,
                        GameConfig.COLORS["light_gray"], 20, "center")
        
        self._draw_text(self.screen, 
                        "方向键/WASD - 移动 | 空格 - 攻击 | E - 对话 | I - 背包 | ESC - 暂停",
                        GameConfig.SCREEN_WIDTH // 2, 510,
                        GameConfig.COLORS["light_gray"], 16, "center")
    
    def _render_game(self):
        pygame.draw.rect(self.screen, GameConfig.COLORS["dark_gray"],
                        (0, GameConfig.GROUND_Y + 40, GameConfig.SCREEN_WIDTH, 100))
        
        for npc in self.level_npcs:
            npc_x = npc.position[0] - self.camera_x
            
            if 0 <= npc_x <= GameConfig.SCREEN_WIDTH:
                pygame.draw.rect(self.screen, GameConfig.COLORS["blue"],
                                (npc_x - 20, npc.position[1] - 60, 40, 60))
                
                self._draw_text(self.screen, npc.name, npc_x, npc.position[1] - 80,
                               GameConfig.COLORS["white"], 18, "center")
                
                interaction_range = 100
                if abs(self.player_x - npc_x) < interaction_range:
                    self._draw_text(self.screen, "[E] 对话", npc_x, npc.position[1] - 100,
                                   GameConfig.COLORS["yellow"], 14, "center")
        
        for monster in self.level_monsters:
            monster_x = monster.position[0] - self.camera_x
            
            if 0 <= monster_x <= GameConfig.SCREEN_WIDTH:
                pygame.draw.rect(self.screen, GameConfig.COLORS["red"],
                                (monster_x - 25, monster.position[1] - 50, 50, 50))
                
                hp_ratio = monster.current_hp / monster.stats.max_hp
                pygame.draw.rect(self.screen, GameConfig.COLORS["dark_gray"],
                                (monster_x - 25, monster.position[1] - 70, 50, 8))
                pygame.draw.rect(self.screen, GameConfig.COLORS["hp_red"],
                                (monster_x - 25, monster.position[1] - 70, int(50 * hp_ratio), 8))
                
                self._draw_text(self.screen, monster.name, monster_x, monster.position[1] - 90,
                               GameConfig.COLORS["white"], 16, "center")
        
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
                self._draw_text(self.screen, "出口", exit_x, GameConfig.GROUND_Y - 80,
                               GameConfig.COLORS["white"], 20, "center")
                
                if len(self.level_monsters) == 0:
                    self._draw_text(self.screen, "可以通过了！", exit_x, GameConfig.GROUND_Y - 105,
                                   GameConfig.COLORS["green"], 14, "center")
        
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
        pygame.draw.rect(self.screen, GameConfig.COLORS["hp_red"], 
                        (15, 15, int(210 * hp_ratio), 30))
        self._draw_text(self.screen, f"HP: {self.hero.current_hp}/{total_stats.max_hp}",
                        25, 18, GameConfig.COLORS["white"], 18)
        
        pygame.draw.rect(self.screen, GameConfig.COLORS["dark_gray"], (15, 50, 210, 25))
        pygame.draw.rect(self.screen, GameConfig.COLORS["mp_blue"],
                        (15, 50, int(210 * mp_ratio), 25))
        self._draw_text(self.screen, f"MP: {self.hero.current_mp}/{total_stats.max_mp}",
                        25, 52, GameConfig.COLORS["white"], 16)
        
        pygame.draw.rect(self.screen, GameConfig.COLORS["dark_gray"], (15, 80, 210, 20))
        pygame.draw.rect(self.screen, GameConfig.COLORS["exp_yellow"],
                        (15, 80, int(210 * exp_ratio), 20))
        self._draw_text(self.screen, f"EXP: {self.hero.exp}/{self.hero.exp_to_next}",
                        25, 82, GameConfig.COLORS["white"], 14)
        
        self._draw_text(self.screen, f"等级: {self.hero.level}", 15, 110,
                        GameConfig.COLORS["yellow"], 18)
        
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
            self._draw_text(self.screen, f"{i+1}", skill_x + 15, skill_y + 10,
                           GameConfig.COLORS["white"], 16)
            
            if skill.current_cooldown > 0:
                self._draw_text(self.screen, f"{skill.current_cooldown:.1f}s",
                               skill_x + 5, skill_y + 25, GameConfig.COLORS["white"], 12)
        
        self._draw_text(self.screen, "按 I 打开背包 | F3 调试模式", 15, 560,
                        GameConfig.COLORS["light_gray"], 14)
    
    def _render_pause_menu(self):
        overlay = pygame.Surface((GameConfig.SCREEN_WIDTH, GameConfig.SCREEN_HEIGHT))
        overlay.set_alpha(128)
        overlay.fill(GameConfig.COLORS["black"])
        self.screen.blit(overlay, (0, 0))
        
        self._draw_text(self.screen, "游戏暂停",
                        GameConfig.SCREEN_WIDTH // 2, 250,
                        GameConfig.COLORS["yellow"], 48, "center")
        
        self._draw_text(self.screen, "按 ESC 继续游戏",
                        GameConfig.SCREEN_WIDTH // 2, 350,
                        GameConfig.COLORS["white"], 24, "center")
    
    def _render_dialogue(self):
        if not self.current_dialogue_node:
            return
        
        if self.current_dialogue_node.is_fullscreen:
            overlay = pygame.Surface((GameConfig.SCREEN_WIDTH, GameConfig.SCREEN_HEIGHT))
            overlay.set_alpha(200)
            overlay.fill(GameConfig.COLORS["black"])
            self.screen.blit(overlay, (0, 0))
            
            self._draw_text(self.screen, self.current_dialogue_node.speaker,
                            GameConfig.SCREEN_WIDTH // 2, 150,
                            GameConfig.COLORS["yellow"], 32, "center")
            
            text = self.current_dialogue_node.text
            words = text.split("，")
            y = 250
            
            for word in words:
                display_text = word + ("，" if word != words[-1] else "")
                self._draw_text(self.screen, display_text,
                                GameConfig.SCREEN_WIDTH // 2, y,
                                GameConfig.COLORS["white"], 24, "center")
                y += 50
            
            self._draw_text(self.screen, "按空格或回车继续...",
                            GameConfig.SCREEN_WIDTH // 2, 500,
                            GameConfig.COLORS["light_gray"], 18, "center")
        else:
            pygame.draw.rect(self.screen, GameConfig.COLORS["dark_gray"],
                            (50, 400, GameConfig.SCREEN_WIDTH - 100, 150))
            pygame.draw.rect(self.screen, GameConfig.COLORS["light_gray"],
                            (50, 400, GameConfig.SCREEN_WIDTH - 100, 150), 2)
            
            self._draw_text(self.screen, f"【{self.current_dialogue_node.speaker}】",
                            70, 410, GameConfig.COLORS["yellow"], 20)
            
            text = self.current_dialogue_node.text
            max_chars_per_line = 50
            lines = [text[i:i+max_chars_per_line] for i in range(0, len(text), max_chars_per_line)]
            
            y = 440
            for line in lines:
                self._draw_text(self.screen, line, 70, y,
                               GameConfig.COLORS["white"], 18)
                y += 30
            
            if self.current_dialogue_node.choices:
                for i, choice in enumerate(self.current_dialogue_node.choices):
                    self._draw_text(self.screen, f"{i+1}. {choice['text']}",
                                   70, y + i * 30, GameConfig.COLORS["light_gray"], 16)
            else:
                self._draw_text(self.screen, "按空格或回车继续...",
                               GameConfig.SCREEN_WIDTH - 180, 520,
                               GameConfig.COLORS["light_gray"], 14)
    
    def _render_inventory(self):
        overlay = pygame.Surface((GameConfig.SCREEN_WIDTH, GameConfig.SCREEN_HEIGHT))
        overlay.set_alpha(200)
        overlay.fill(GameConfig.COLORS["black"])
        self.screen.blit(overlay, (0, 0))
        
        pygame.draw.rect(self.screen, GameConfig.COLORS["dark_gray"],
                        (50, 50, 700, 500))
        pygame.draw.rect(self.screen, GameConfig.COLORS["light_gray"],
                        (50, 50, 700, 500), 2)
        
        self._draw_text(self.screen, "背包", 400, 70,
                        GameConfig.COLORS["yellow"], 32, "center")
        
        if not self.hero:
            return
        
        total_stats = self.hero.total_stats
        
        self._draw_text(self.screen, "【英雄属性】", 80, 110,
                        GameConfig.COLORS["white"], 20)
        
        self._draw_text(self.screen, f"等级: {self.hero.level}", 80, 140,
                        GameConfig.COLORS["light_gray"], 16)
        self._draw_text(self.screen, f"力量: {total_stats.strength}", 80, 165,
                        GameConfig.COLORS["light_gray"], 16)
        self._draw_text(self.screen, f"敏捷: {total_stats.agility}", 80, 190,
                        GameConfig.COLORS["light_gray"], 16)
        self._draw_text(self.screen, f"智力: {total_stats.intelligence}", 80, 215,
                        GameConfig.COLORS["light_gray"], 16)
        self._draw_text(self.screen, f"体质: {total_stats.vitality}", 80, 240,
                        GameConfig.COLORS["light_gray"], 16)
        self._draw_text(self.screen, f"幸运: {total_stats.luck}", 80, 265,
                        GameConfig.COLORS["light_gray"], 16)
        
        self._draw_text(self.screen, "【已装备】", 300, 110,
                        GameConfig.COLORS["white"], 20)
        
        weapon_name = self.hero.equipped_weapon.name if self.hero.equipped_weapon else "无"
        armor_name = self.hero.equipped_armor.name if self.hero.equipped_armor else "无"
        accessory_name = self.hero.equipped_accessory.name if self.hero.equipped_accessory else "无"
        
        self._draw_text(self.screen, f"武器: {weapon_name}", 300, 140,
                        GameConfig.COLORS["light_gray"], 16)
        self._draw_text(self.screen, f"护甲: {armor_name}", 300, 165,
                        GameConfig.COLORS["light_gray"], 16)
        self._draw_text(self.screen, f"饰品: {accessory_name}", 300, 190,
                        GameConfig.COLORS["light_gray"], 16)
        
        self._draw_text(self.screen, "【技能列表】", 80, 310,
                        GameConfig.COLORS["white"], 20)
        
        for i, skill in enumerate(self.hero.skills):
            y = 340 + i * 45
            color = GameConfig.COLORS["green"] if skill.unlocked else GameConfig.COLORS["dark_gray"]
            
            pygame.draw.rect(self.screen, color, (80, y, 600, 40))
            
            status = "已解锁" if skill.unlocked else f"等级 {skill.unlock_level} 解锁"
            self._draw_text(self.screen, f"{skill.name} - {skill.description}",
                           90, y + 5, GameConfig.COLORS["white"], 14)
            self._draw_text(self.screen, f"消耗MP: {skill.mp_cost} | {status}",
                           90, y + 22, GameConfig.COLORS["light_gray"], 12)
        
        self._draw_text(self.screen, "按 I 或 ESC 关闭背包", 400, 530,
                        GameConfig.COLORS["light_gray"], 16, "center")
    
    def _render_shop(self):
        overlay = pygame.Surface((GameConfig.SCREEN_WIDTH, GameConfig.SCREEN_HEIGHT))
        overlay.set_alpha(200)
        overlay.fill(GameConfig.COLORS["black"])
        self.screen.blit(overlay, (0, 0))
        
        pygame.draw.rect(self.screen, GameConfig.COLORS["dark_gray"],
                        (100, 80, 600, 440))
        pygame.draw.rect(self.screen, GameConfig.COLORS["light_gray"],
                        (100, 80, 600, 440), 2)
        
        self._draw_text(self.screen, "商店", 400, 110,
                        GameConfig.COLORS["yellow"], 32, "center")
        
        self._draw_text(self.screen, "商店功能开发中...", 400, 250,
                        GameConfig.COLORS["light_gray"], 24, "center")
        
        self._draw_text(self.screen, "按 ESC 返回游戏", 400, 350,
                        GameConfig.COLORS["white"], 18, "center")
    
    def _render_victory(self):
        self.screen.fill((50, 80, 50))
        
        self._draw_text(self.screen, "恭喜！",
                        GameConfig.SCREEN_WIDTH // 2, 200,
                        GameConfig.COLORS["yellow"], 64, "center")
        
        self._draw_text(self.screen, "你击败了龙领主，拯救了整个王国！",
                        GameConfig.SCREEN_WIDTH // 2, 300,
                        GameConfig.COLORS["white"], 28, "center")
        
        self._draw_text(self.screen, "你成为了传说中的勇者！",
                        GameConfig.SCREEN_WIDTH // 2, 350,
                        GameConfig.COLORS["light_gray"], 24, "center")
        
        if self.hero:
            self._draw_text(self.screen, f"最终等级: {self.hero.level}",
                            GameConfig.SCREEN_WIDTH // 2, 420,
                            GameConfig.COLORS["yellow"], 20, "center")
        
        self._draw_text(self.screen, "按 Enter 返回主菜单",
                        GameConfig.SCREEN_WIDTH // 2, 500,
                        GameConfig.COLORS["white"], 20, "center")
    
    def _render_game_over(self):
        self.screen.fill((80, 20, 20))
        
        self._draw_text(self.screen, "游戏结束",
                        GameConfig.SCREEN_WIDTH // 2, 200,
                        GameConfig.COLORS["red"], 64, "center")
        
        self._draw_text(self.screen, "勇者倒下了...",
                        GameConfig.SCREEN_WIDTH // 2, 320,
                        GameConfig.COLORS["white"], 28, "center")
        
        if self.hero:
            self._draw_text(self.screen, f"最终等级: {self.hero.level}",
                            GameConfig.SCREEN_WIDTH // 2, 400,
                            GameConfig.COLORS["light_gray"], 20, "center")
        
        self._draw_text(self.screen, "按 Enter 返回主菜单",
                        GameConfig.SCREEN_WIDTH // 2, 480,
                        GameConfig.COLORS["white"], 20, "center")
    
    def _render_debug_info(self):
        debug_info = [
            f"状态: {self.state}",
            f"位置: ({self.player_x:.0f}, {self.player_y:.0f})",
            f"速度: ({self.player_vx:.0f}, {self.player_vy:.0f})",
            f"跳跃: {self.is_jumping}",
            f"攻击: {self.is_attacking}",
            f"关卡: {self.current_level.name if self.current_level else '无'}",
            f"怪物数量: {len(self.level_monsters)}",
            f"帧率: {self.clock.get_fps():.1f}",
        ]
        
        y = 150
        for info in debug_info:
            self._draw_text(self.screen, info, 
                           GameConfig.SCREEN_WIDTH - 20, y,
                           GameConfig.COLORS["green"], 14, "right")
            y += 25
    
    def run(self):
        print("=" * 50)
        print("      勇者传说 - 横版闯关冒险游戏")
        print("=" * 50)
        print()
        print("操作说明:")
        print("  - 方向键/WASD: 移动")
        print("  - 空格键: 攻击")
        print("  - E键: 与NPC对话")
        print("  - I键: 打开背包")
        print("  - ESC键: 暂停游戏")
        print("  - F3键: 切换调试模式")
        print("  - 数字键1-5: 使用技能")
        print()
        print("=" * 50)
        print("按 Enter 开始游戏...")
        print("=" * 50)

        self._wait_for_user_focus()

        while self.running:
            try:
                self.handle_events()
                
                # 直接在主循环中检查键盘状态
                pygame.event.pump()
                keys = pygame.key.get_pressed()
                if self.state == GameState.PLAYING:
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
                        print("玩家跳跃")
                    if keys[pygame.K_SPACE] and not self.is_attacking:
                        print("玩家攻击")
                        self.is_attacking = True
                        self.attack_timer = 30
                        self._check_attack_collision()
                    if keys[pygame.K_i]:
                        print("打开背包")
                        self.state = GameState.INVENTORY
                    if keys[pygame.K_e]:
                        print("与NPC对话")
                        self._check_npc_interaction()
                    if keys[pygame.K_ESCAPE]:
                        print("暂停游戏")
                        self.state = GameState.PAUSED
                elif self.state == GameState.TUTORIAL or self.state == GameState.DIALOGUE:
                    if keys[pygame.K_SPACE] or keys[pygame.K_RETURN]:
                        print("推进对话")
                        self._advance_dialogue()
                elif self.state == GameState.PAUSED:
                    if keys[pygame.K_ESCAPE]:
                        print("继续游戏")
                        self.state = GameState.PLAYING
                elif self.state == GameState.MENU:
                    if keys[pygame.K_RETURN]:
                        print("开始游戏")
                        self.initialize()
                if keys[pygame.K_F3]:
                    self.debug_mode = not self.debug_mode
                    print(f"调试模式: {self.debug_mode}")
                
                self.update()
                self.render()
                self.clock.tick(GameConfig.FPS)
            except Exception as e:
                print(f"游戏循环错误: {e}")
                import traceback
                traceback.print_exc()
                break
        
        pygame.quit()
        print("游戏已退出")
        sys.exit()


def main():
    try:
        game = GameEngine()
        game.run()
    except Exception as e:
        print(f"启动游戏失败: {e}")
        import traceback
        traceback.print_exc()
        pygame.quit()
        sys.exit(1)


if __name__ == "__main__":
    main()
