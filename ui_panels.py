import sys
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QListWidget, QListWidgetItem, QTabWidget,
    QGroupBox, QSlider, QCheckBox, QMessageBox, QFrame, QSplitter
)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont, QColor, QPalette
from typing import Optional, List
from models import Hero, Equipment, Skill


class HeroStatsPanel(QWidget):
    def __init__(self, hero: Optional[Hero] = None, parent=None):
        super().__init__(parent)
        self.hero = hero
        self.init_ui()
    
    def init_ui(self):
        layout = QVBoxLayout(self)
        
        title_label = QLabel("英雄属性")
        title_label.setFont(QFont("Microsoft YaHei", 18, QFont.Bold))
        title_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(title_label)
        
        stats_group = QGroupBox("基础属性")
        stats_layout = QVBoxLayout(stats_group)
        
        self.stats_labels = {}
        stats_names = [
            ("level", "等级"),
            ("strength", "力量"),
            ("agility", "敏捷"),
            ("intelligence", "智力"),
            ("vitality", "体质"),
            ("luck", "幸运")
        ]
        
        for attr, name in stats_names:
            row_layout = QHBoxLayout()
            label = QLabel(f"{name}:")
            label.setFont(QFont("Microsoft YaHei", 12))
            value_label = QLabel("0")
            value_label.setFont(QFont("Microsoft YaHei", 12))
            value_label.setStyleSheet("color: #FFD700;")
            
            row_layout.addWidget(label)
            row_layout.addStretch()
            row_layout.addWidget(value_label)
            
            stats_layout.addLayout(row_layout)
            self.stats_labels[attr] = value_label
        
        layout.addWidget(stats_group)
        
        derived_group = QGroupBox("派生属性")
        derived_layout = QVBoxLayout(derived_group)
        
        self.derived_labels = {}
        derived_names = [
            ("max_hp", "最大生命值"),
            ("max_mp", "最大魔法值"),
            ("attack", "攻击力"),
            ("defense", "防御力"),
            ("speed", "速度"),
            ("crit_chance", "暴击率")
        ]
        
        for attr, name in derived_names:
            row_layout = QHBoxLayout()
            label = QLabel(f"{name}:")
            label.setFont(QFont("Microsoft YaHei", 12))
            value_label = QLabel("0")
            value_label.setFont(QFont("Microsoft YaHei", 12))
            value_label.setStyleSheet("color: #00BFFF;")
            
            row_layout.addWidget(label)
            row_layout.addStretch()
            row_layout.addWidget(value_label)
            
            derived_layout.addLayout(row_layout)
            self.derived_labels[attr] = value_label
        
        layout.addWidget(derived_group)
        
        exp_group = QGroupBox("经验值")
        exp_layout = QVBoxLayout(exp_group)
        
        self.exp_label = QLabel("经验: 0 / 100")
        self.exp_label.setFont(QFont("Microsoft YaHei", 12))
        exp_layout.addWidget(self.exp_label)
        
        layout.addWidget(exp_group)
        
        layout.addStretch()
    
    def update_hero(self, hero: Hero):
        self.hero = hero
        if not hero:
            return
        
        total_stats = hero.total_stats
        
        self.stats_labels["level"].setText(str(hero.level))
        self.stats_labels["strength"].setText(str(total_stats.strength))
        self.stats_labels["agility"].setText(str(total_stats.agility))
        self.stats_labels["intelligence"].setText(str(total_stats.intelligence))
        self.stats_labels["vitality"].setText(str(total_stats.vitality))
        self.stats_labels["luck"].setText(str(total_stats.luck))
        
        self.derived_labels["max_hp"].setText(str(total_stats.max_hp))
        self.derived_labels["max_mp"].setText(str(total_stats.max_mp))
        self.derived_labels["attack"].setText(str(total_stats.attack))
        self.derived_labels["defense"].setText(str(total_stats.defense))
        self.derived_labels["speed"].setText(str(total_stats.speed))
        self.derived_labels["crit_chance"].setText(f"{total_stats.crit_chance:.1%}")
        
        self.exp_label.setText(f"经验: {hero.exp} / {hero.exp_to_next}")


class EquipmentPanel(QWidget):
    equipment_changed = Signal()
    
    def __init__(self, hero: Optional[Hero] = None, parent=None):
        super().__init__(parent)
        self.hero = hero
        self.init_ui()
    
    def init_ui(self):
        layout = QVBoxLayout(self)
        
        title_label = QLabel("装备管理")
        title_label.setFont(QFont("Microsoft YaHei", 18, QFont.Bold))
        title_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(title_label)
        
        equipped_group = QGroupBox("已装备")
        equipped_layout = QVBoxLayout(equipped_group)
        
        self.equipped_labels = {}
        slots = [
            ("weapon", "武器"),
            ("armor", "护甲"),
            ("accessory", "饰品")
        ]
        
        for slot, name in slots:
            row_layout = QHBoxLayout()
            label = QLabel(f"{name}:")
            label.setFont(QFont("Microsoft YaHei", 12))
            value_label = QLabel("无")
            value_label.setFont(QFont("Microsoft YaHei", 12))
            value_label.setStyleSheet("color: #AAAAAA;")
            
            row_layout.addWidget(label)
            row_layout.addStretch()
            row_layout.addWidget(value_label)
            
            equipped_layout.addLayout(row_layout)
            self.equipped_labels[slot] = value_label
        
        layout.addWidget(equipped_group)
        
        inventory_group = QGroupBox("背包中的装备")
        inventory_layout = QVBoxLayout(inventory_group)
        
        self.equipment_list = QListWidget()
        self.equipment_list.setFont(QFont("Microsoft YaHei", 11))
        self.equipment_list.itemClicked.connect(self.on_item_selected)
        inventory_layout.addWidget(self.equipment_list)
        
        button_layout = QHBoxLayout()
        
        self.equip_button = QPushButton("装备")
        self.equip_button.setFont(QFont("Microsoft YaHei", 12))
        self.equip_button.clicked.connect(self.equip_selected)
        self.equip_button.setEnabled(False)
        
        button_layout.addWidget(self.equip_button)
        button_layout.addStretch()
        
        inventory_layout.addLayout(button_layout)
        layout.addWidget(inventory_group)
        
        self.selected_item = None
    
    def update_hero(self, hero: Hero):
        self.hero = hero
        if not hero:
            return
        
        weapon_name = hero.equipped_weapon.name if hero.equipped_weapon else "无"
        armor_name = hero.equipped_armor.name if hero.equipped_armor else "无"
        accessory_name = hero.equipped_accessory.name if hero.equipped_accessory else "无"
        
        self.equipped_labels["weapon"].setText(weapon_name)
        self.equipped_labels["armor"].setText(armor_name)
        self.equipped_labels["accessory"].setText(accessory_name)
        
        if weapon_name != "无":
            self.equipped_labels["weapon"].setStyleSheet("color: #FFD700;")
        else:
            self.equipped_labels["weapon"].setStyleSheet("color: #AAAAAA;")
        
        if armor_name != "无":
            self.equipped_labels["armor"].setStyleSheet("color: #FFD700;")
        else:
            self.equipped_labels["armor"].setStyleSheet("color: #AAAAAA;")
        
        if accessory_name != "无":
            self.equipped_labels["accessory"].setStyleSheet("color: #FFD700;")
        else:
            self.equipped_labels["accessory"].setStyleSheet("color: #AAAAAA;")
        
        self.equipment_list.clear()
        for item in hero.inventory.get_equipment():
            if not item.equipped:
                list_item = QListWidgetItem(f"{item.name} (等级 {item.required_level}+)")
                list_item.setData(Qt.UserRole, item)
                
                if item.rarity == "legendary":
                    list_item.setForeground(QColor("#FF8C00"))
                elif item.rarity == "rare":
                    list_item.setForeground(QColor("#9370DB"))
                elif item.rarity == "uncommon":
                    list_item.setForeground(QColor("#1E90FF"))
                else:
                    list_item.setForeground(QColor("#FFFFFF"))
                
                self.equipment_list.addItem(list_item)
        
        self.equip_button.setEnabled(False)
        self.selected_item = None
    
    def on_item_selected(self, item):
        self.selected_item = item.data(Qt.UserRole)
        if self.selected_item and self.hero:
            can_equip = self.selected_item.required_level <= self.hero.level
            self.equip_button.setEnabled(can_equip)
            
            if not can_equip:
                QMessageBox.warning(self, "无法装备", 
                    f"需要等级 {self.selected_item.required_level} 才能装备此物品。")
    
    def equip_selected(self):
        if not self.selected_item or not self.hero:
            return
        
        if self.hero.equip_item(self.selected_item):
            QMessageBox.information(self, "装备成功", 
                f"成功装备 {self.selected_item.name}！")
            self.equipment_changed.emit()
        else:
            QMessageBox.warning(self, "装备失败", 
                f"无法装备 {self.selected_item.name}。")


class SkillPanel(QWidget):
    def __init__(self, hero: Optional[Hero] = None, parent=None):
        super().__init__(parent)
        self.hero = hero
        self.init_ui()
    
    def init_ui(self):
        layout = QVBoxLayout(self)
        
        title_label = QLabel("技能列表")
        title_label.setFont(QFont("Microsoft YaHei", 18, QFont.Bold))
        title_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(title_label)
        
        self.skill_list = QListWidget()
        self.skill_list.setFont(QFont("Microsoft YaHei", 11))
        layout.addWidget(self.skill_list)
        
        info_group = QGroupBox("技能详情")
        info_layout = QVBoxLayout(info_group)
        
        self.skill_name_label = QLabel("选择一个技能查看详情")
        self.skill_name_label.setFont(QFont("Microsoft YaHei", 14, QFont.Bold))
        info_layout.addWidget(self.skill_name_label)
        
        self.skill_desc_label = QLabel("")
        self.skill_desc_label.setFont(QFont("Microsoft YaHei", 11))
        self.skill_desc_label.setWordWrap(True)
        info_layout.addWidget(self.skill_desc_label)
        
        self.skill_mp_label = QLabel("")
        self.skill_mp_label.setFont(QFont("Microsoft YaHei", 11))
        info_layout.addWidget(self.skill_mp_label)
        
        self.skill_damage_label = QLabel("")
        self.skill_damage_label.setFont(QFont("Microsoft YaHei", 11))
        info_layout.addWidget(self.skill_damage_label)
        
        self.skill_cooldown_label = QLabel("")
        self.skill_cooldown_label.setFont(QFont("Microsoft YaHei", 11))
        info_layout.addWidget(self.skill_cooldown_label)
        
        self.skill_unlock_label = QLabel("")
        self.skill_unlock_label.setFont(QFont("Microsoft YaHei", 11))
        info_layout.addWidget(self.skill_unlock_label)
        
        layout.addWidget(info_group)
        
        self.skill_list.itemClicked.connect(self.on_skill_selected)
    
    def update_hero(self, hero: Hero):
        self.hero = hero
        if not hero:
            return
        
        self.skill_list.clear()
        for i, skill in enumerate(hero.skills):
            status = "✓" if skill.unlocked else f"锁(等级{skill.unlock_level})"
            list_item = QListWidgetItem(f"[{i+1}] {skill.name} - {status}")
            list_item.setData(Qt.UserRole, skill)
            
            if skill.unlocked:
                list_item.setForeground(QColor("#00FF00"))
            else:
                list_item.setForeground(QColor("#888888"))
            
            self.skill_list.addItem(list_item)
    
    def on_skill_selected(self, item):
        skill = item.data(Qt.UserRole)
        if not skill:
            return
        
        self.skill_name_label.setText(skill.name)
        self.skill_desc_label.setText(skill.description)
        
        if skill.mp_cost > 0:
            self.skill_mp_label.setText(f"消耗MP: {skill.mp_cost}")
            self.skill_mp_label.show()
        else:
            self.skill_mp_label.hide()
        
        if skill.damage > 0:
            self.skill_damage_label.setText(f"伤害: {skill.damage}")
            self.skill_damage_label.show()
        elif skill.heal > 0:
            self.skill_damage_label.setText(f"治疗: {skill.heal}")
            self.skill_damage_label.show()
        else:
            self.skill_damage_label.hide()
        
        if skill.cooldown > 0:
            self.skill_cooldown_label.setText(f"冷却时间: {skill.cooldown}秒")
            self.skill_cooldown_label.show()
        else:
            self.skill_cooldown_label.hide()
        
        if skill.unlocked:
            self.skill_unlock_label.setText("状态: 已解锁")
            self.skill_unlock_label.setStyleSheet("color: #00FF00;")
        else:
            self.skill_unlock_label.setText(f"状态: 等级 {skill.unlock_level} 解锁")
            self.skill_unlock_label.setStyleSheet("color: #FF6666;")
        self.skill_unlock_label.show()


class SettingsPanel(QWidget):
    settings_changed = Signal()
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.init_ui()
    
    def init_ui(self):
        layout = QVBoxLayout(self)
        
        title_label = QLabel("游戏设置")
        title_label.setFont(QFont("Microsoft YaHei", 18, QFont.Bold))
        title_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(title_label)
        
        display_group = QGroupBox("显示设置")
        display_layout = QVBoxLayout(display_group)
        
        self.fullscreen_check = QCheckBox("全屏模式")
        self.fullscreen_check.setFont(QFont("Microsoft YaHei", 12))
        self.fullscreen_check.stateChanged.connect(self.on_settings_changed)
        display_layout.addWidget(self.fullscreen_check)
        
        self.show_fps_check = QCheckBox("显示 FPS")
        self.show_fps_check.setFont(QFont("Microsoft YaHei", 12))
        self.show_fps_check.stateChanged.connect(self.on_settings_changed)
        display_layout.addWidget(self.show_fps_check)
        
        layout.addWidget(display_group)
        
        audio_group = QGroupBox("音频设置")
        audio_layout = QVBoxLayout(audio_group)
        
        volume_layout = QHBoxLayout()
        volume_label = QLabel("音量:")
        volume_label.setFont(QFont("Microsoft YaHei", 12))
        
        self.volume_slider = QSlider(Qt.Horizontal)
        self.volume_slider.setRange(0, 100)
        self.volume_slider.setValue(80)
        self.volume_slider.valueChanged.connect(self.on_settings_changed)
        
        self.volume_value_label = QLabel("80%")
        self.volume_value_label.setFont(QFont("Microsoft YaHei", 12))
        self.volume_value_label.setMinimumWidth(50)
        
        volume_layout.addWidget(volume_label)
        volume_layout.addWidget(self.volume_slider)
        volume_layout.addWidget(self.volume_value_label)
        
        audio_layout.addLayout(volume_layout)
        
        self.mute_check = QCheckBox("静音")
        self.mute_check.setFont(QFont("Microsoft YaHei", 12))
        self.mute_check.stateChanged.connect(self.on_settings_changed)
        audio_layout.addWidget(self.mute_check)
        
        layout.addWidget(audio_group)
        
        game_group = QGroupBox("游戏设置")
        game_layout = QVBoxLayout(game_group)
        
        self.show_hud_check = QCheckBox("显示 HUD")
        self.show_hud_check.setFont(QFont("Microsoft YaHei", 12))
        self.show_hud_check.setChecked(True)
        self.show_hud_check.stateChanged.connect(self.on_settings_changed)
        game_layout.addWidget(self.show_hud_check)
        
        self.auto_heal_check = QCheckBox("自动使用治疗技能")
        self.auto_heal_check.setFont(QFont("Microsoft YaHei", 12))
        self.auto_heal_check.stateChanged.connect(self.on_settings_changed)
        game_layout.addWidget(self.auto_heal_check)
        
        layout.addWidget(game_group)
        
        layout.addStretch()
        
        button_layout = QHBoxLayout()
        
        self.reset_button = QPushButton("恢复默认设置")
        self.reset_button.setFont(QFont("Microsoft YaHei", 12))
        self.reset_button.clicked.connect(self.reset_settings)
        
        button_layout.addStretch()
        button_layout.addWidget(self.reset_button)
        
        layout.addLayout(button_layout)
    
    def on_settings_changed(self):
        self.volume_value_label.setText(f"{self.volume_slider.value()}%")
        self.settings_changed.emit()
    
    def reset_settings(self):
        self.fullscreen_check.setChecked(False)
        self.show_fps_check.setChecked(False)
        self.volume_slider.setValue(80)
        self.mute_check.setChecked(False)
        self.show_hud_check.setChecked(True)
        self.auto_heal_check.setChecked(False)


class HeroDetailWindow(QMainWindow):
    def __init__(self, hero: Optional[Hero] = None, parent=None):
        super().__init__(parent)
        self.hero = hero
        
        self.setWindowTitle("勇者传说 - 英雄详情")
        self.setMinimumSize(900, 700)
        
        self.init_ui()
    
    def init_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        main_layout = QVBoxLayout(central_widget)
        
        header_label = QLabel("勇者传说 - 英雄管理面板")
        header_label.setFont(QFont("Microsoft YaHei", 20, QFont.Bold))
        header_label.setAlignment(Qt.AlignCenter)
        header_label.setStyleSheet("color: #FFD700; padding: 10px;")
        main_layout.addWidget(header_label)
        
        self.tab_widget = QTabWidget()
        self.tab_widget.setFont(QFont("Microsoft YaHei", 12))
        
        self.stats_panel = HeroStatsPanel(self.hero)
        self.tab_widget.addTab(self.stats_panel, "属性")
        
        self.equipment_panel = EquipmentPanel(self.hero)
        self.equipment_panel.equipment_changed.connect(self.on_equipment_changed)
        self.tab_widget.addTab(self.equipment_panel, "装备")
        
        self.skill_panel = SkillPanel(self.hero)
        self.tab_widget.addTab(self.skill_panel, "技能")
        
        self.settings_panel = SettingsPanel()
        self.tab_widget.addTab(self.settings_panel, "设置")
        
        main_layout.addWidget(self.tab_widget)
        
        bottom_layout = QHBoxLayout()
        
        self.refresh_button = QPushButton("刷新")
        self.refresh_button.setFont(QFont("Microsoft YaHei", 12))
        self.refresh_button.setMinimumWidth(100)
        self.refresh_button.clicked.connect(self.refresh_all)
        
        self.close_button = QPushButton("关闭")
        self.close_button.setFont(QFont("Microsoft YaHei", 12))
        self.close_button.setMinimumWidth(100)
        self.close_button.clicked.connect(self.close)
        
        bottom_layout.addStretch()
        bottom_layout.addWidget(self.refresh_button)
        bottom_layout.addWidget(self.close_button)
        bottom_layout.addStretch()
        
        main_layout.addLayout(bottom_layout)
        
        self.apply_styles()
    
    def apply_styles(self):
        self.setStyleSheet("""
            QMainWindow {
                background-color: #1a1a2e;
            }
            QWidget {
                background-color: #1a1a2e;
                color: #ffffff;
            }
            QTabWidget::pane {
                border: 2px solid #4a4a6a;
                border-radius: 5px;
                background-color: #16213e;
            }
            QTabBar::tab {
                background-color: #0f3460;
                color: #ffffff;
                padding: 10px 20px;
                border-top-left-radius: 5px;
                border-top-right-radius: 5px;
                margin-right: 2px;
            }
            QTabBar::tab:selected {
                background-color: #16213e;
                border-bottom: 2px solid #FFD700;
            }
            QTabBar::tab:hover {
                background-color: #1a4a7a;
            }
            QGroupBox {
                border: 2px solid #4a4a6a;
                border-radius: 5px;
                margin-top: 15px;
                padding-top: 15px;
                background-color: #16213e;
                font-weight: bold;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px;
                color: #FFD700;
            }
            QPushButton {
                background-color: #0f3460;
                border: 2px solid #4a4a6a;
                border-radius: 5px;
                padding: 8px 16px;
                color: #ffffff;
            }
            QPushButton:hover {
                background-color: #1a4a7a;
                border-color: #FFD700;
            }
            QPushButton:pressed {
                background-color: #0a2540;
            }
            QPushButton:disabled {
                background-color: #333333;
                color: #666666;
                border-color: #444444;
            }
            QListWidget {
                background-color: #0f3460;
                border: 2px solid #4a4a6a;
                border-radius: 5px;
                padding: 5px;
            }
            QListWidget::item {
                padding: 8px;
                border-radius: 3px;
            }
            QListWidget::item:selected {
                background-color: #1a4a7a;
                border: 1px solid #FFD700;
            }
            QListWidget::item:hover {
                background-color: #16213e;
            }
            QSlider::groove:horizontal {
                border: 1px solid #4a4a6a;
                height: 8px;
                background: #0f3460;
                border-radius: 4px;
            }
            QSlider::handle:horizontal {
                background: #FFD700;
                border: 1px solid #4a4a6a;
                width: 20px;
                margin: -6px 0;
                border-radius: 10px;
            }
            QSlider::handle:horizontal:hover {
                background: #FFA500;
            }
            QCheckBox {
                spacing: 10px;
            }
            QCheckBox::indicator {
                width: 20px;
                height: 20px;
                border: 2px solid #4a4a6a;
                border-radius: 3px;
                background-color: #0f3460;
            }
            QCheckBox::indicator:checked {
                background-color: #FFD700;
                border-color: #FFD700;
            }
            QCheckBox::indicator:hover {
                border-color: #FFD700;
            }
        """)
    
    def update_hero(self, hero: Hero):
        self.hero = hero
        self.stats_panel.update_hero(hero)
        self.equipment_panel.update_hero(hero)
        self.skill_panel.update_hero(hero)
    
    def on_equipment_changed(self):
        if self.hero:
            self.stats_panel.update_hero(self.hero)
    
    def refresh_all(self):
        if self.hero:
            self.update_hero(self.hero)


def main():
    app = QApplication(sys.argv)
    
    from game_data import create_starting_hero
    hero = create_starting_hero()
    
    window = HeroDetailWindow(hero)
    window.show()
    
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
