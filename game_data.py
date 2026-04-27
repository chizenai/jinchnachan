from models import (
    Hero, Stats, Skill, Equipment, Inventory,
    EquipmentType, SkillType, NPC, Monster,
    Quest, QuestStatus, Level, DialogueTree, DialogueNode, Story
)

def create_starting_hero() -> Hero:
    basic_sword = Equipment(
        id="iron_sword",
        name="铁剑",
        type=EquipmentType.WEAPON,
        description="一把普通的铁剑，是新手冒险者的首选武器。",
        stats_bonus=Stats(strength=5),
        required_level=1,
        rarity="common",
        value=50
    )
    
    basic_armor = Equipment(
        id="leather_armor",
        name="皮甲",
        type=EquipmentType.ARMOR,
        description="简单的皮革护甲，提供基础的防护。",
        stats_bonus=Stats(vitality=3),
        required_level=1,
        rarity="common",
        value=40
    )
    
    slash_skill = Skill(
        id="slash",
        name="挥砍",
        description="基础的剑技，对敌人造成普通伤害。",
        type=SkillType.ACTIVE,
        mp_cost=0,
        damage=10,
        cooldown=1.0,
        unlock_level=1,
        unlocked=True
    )
    
    power_strike = Skill(
        id="power_strike",
        name="重击",
        description="蓄力攻击，造成更高的伤害。",
        type=SkillType.ACTIVE,
        mp_cost=10,
        damage=25,
        cooldown=3.0,
        unlock_level=3,
        unlocked=False
    )
    
    healing_skill = Skill(
        id="heal",
        name="治愈",
        description="恢复自身生命值。",
        type=SkillType.ACTIVE,
        mp_cost=15,
        heal=30,
        cooldown=5.0,
        unlock_level=5,
        unlocked=False
    )
    
    fire_slash = Skill(
        id="fire_slash",
        name="火焰斩",
        description="附魔火焰的剑技，造成大量伤害。",
        type=SkillType.ACTIVE,
        mp_cost=25,
        damage=50,
        cooldown=8.0,
        unlock_level=8,
        unlocked=False
    )
    
    thunder_strike = Skill(
        id="thunder_strike",
        name="雷霆一击",
        description="召唤雷电攻击敌人，造成巨额伤害。",
        type=SkillType.ACTIVE,
        mp_cost=40,
        damage=80,
        cooldown=12.0,
        unlock_level=12,
        unlocked=False
    )
    
    inventory = Inventory()
    inventory.add_item(basic_sword)
    inventory.add_item(basic_armor)
    
    hero = Hero(
        id="player",
        name="勇者",
        level=1,
        exp=0,
        exp_to_next=100,
        stats=Stats(
            strength=15,
            agility=10,
            intelligence=8,
            vitality=12,
            luck=5
        ),
        skills=[slash_skill, power_strike, healing_skill, fire_slash, thunder_strike],
        inventory=inventory
    )
    
    hero.equip_item(basic_sword)
    hero.equip_item(basic_armor)
    
    hero.current_hp = hero.total_stats.max_hp
    hero.current_mp = hero.total_stats.max_mp
    
    return hero


def create_npcs() -> dict:
    elder_npc = NPC(
        id="elder",
        name="村长",
        description="村庄的长者，看起来很有智慧。",
        dialogues=[
            "欢迎来到和平村，年轻的冒险者。",
            "最近森林里出现了很多怪物，村民们都很害怕。",
            "你能帮助我们解决这个问题吗？"
        ],
        has_quest=True,
        quest_id="forest_clear",
        position=(200, 400)
    )
    
    merchant_npc = NPC(
        id="merchant",
        name="商人",
        description="一位游历四方的商人，售卖各种装备和物品。",
        dialogues=[
            "需要什么装备吗？我这里应有尽有！",
            "看看这些新到的武器，都是上等货色。",
            "冒险者，祝你好运！"
        ],
        is_merchant=True,
        shop_items=[
            Equipment(
                id="steel_sword",
                name="钢剑",
                type=EquipmentType.WEAPON,
                description="比铁剑更坚固的钢制武器。",
                stats_bonus=Stats(strength=10),
                required_level=3,
                rarity="uncommon",
                value=200
            ),
            Equipment(
                id="chain_mail",
                name="锁子甲",
                type=EquipmentType.ARMOR,
                description="由金属环扣组成的护甲，防护性能良好。",
                stats_bonus=Stats(vitality=8),
                required_level=3,
                rarity="uncommon",
                value=180
            ),
            Equipment(
                id="lucky_ring",
                name="幸运戒指",
                type=EquipmentType.ACCESSORY,
                description="增加幸运值的神奇戒指。",
                stats_bonus=Stats(luck=10),
                required_level=2,
                rarity="uncommon",
                value=150
            )
        ],
        position=(400, 400)
    )
    
    healer_npc = NPC(
        id="healer",
        name="治疗师",
        description="村庄中的治疗师，能够恢复冒险者的状态。",
        dialogues=[
            "需要治疗吗？我会尽我所能帮助你。",
            "你的HP和MP已经完全恢复了！",
            "保持健康，继续你的冒险吧！"
        ],
        position=(600, 400)
    )
    
    return {
        "elder": elder_npc,
        "merchant": merchant_npc,
        "healer": healer_npc
    }


def create_monsters() -> dict:
    slime = Monster(
        id="slime",
        name="史莱姆",
        level=1,
        stats=Stats(strength=8, agility=5, intelligence=1, vitality=6, luck=2),
        exp_reward=30,
        gold_reward=10,
        position=(0, 0)
    )
    
    goblin = Monster(
        id="goblin",
        name="哥布林",
        level=2,
        stats=Stats(strength=12, agility=8, intelligence=3, vitality=10, luck=3),
        exp_reward=50,
        gold_reward=20,
        drop_items=[
            Equipment(
                id="goblin_dagger",
                name="哥布林匕首",
                type=EquipmentType.WEAPON,
                description="从哥布林身上缴获的简陋武器。",
                stats_bonus=Stats(strength=3, agility=5),
                required_level=1,
                rarity="common",
                value=30
            )
        ],
        drop_chance=[0.3],
        position=(0, 0)
    )
    
    wolf = Monster(
        id="wolf",
        name="森林狼",
        level=3,
        stats=Stats(strength=15, agility=12, intelligence=2, vitality=12, luck=5),
        exp_reward=70,
        gold_reward=30,
        position=(0, 0)
    )
    
    orc = Monster(
        id="orc",
        name="兽人",
        level=4,
        stats=Stats(strength=20, agility=8, intelligence=3, vitality=18, luck=3),
        exp_reward=100,
        gold_reward=50,
        drop_items=[
            Equipment(
                id="orc_axe",
                name="兽人战斧",
                type=EquipmentType.WEAPON,
                description="兽人使用的沉重战斧。",
                stats_bonus=Stats(strength=12),
                required_level=4,
                rarity="uncommon",
                value=250
            )
        ],
        drop_chance=[0.25],
        position=(0, 0)
    )
    
    skeleton = Monster(
        id="skeleton",
        name="骷髅战士",
        level=5,
        stats=Stats(strength=18, agility=10, intelligence=5, vitality=15, luck=4),
        exp_reward=120,
        gold_reward=60,
        position=(0, 0)
    )
    
    dark_knight = Monster(
        id="dark_knight",
        name="黑暗骑士",
        level=7,
        stats=Stats(strength=25, agility=15, intelligence=10, vitality=22, luck=8),
        exp_reward=200,
        gold_reward=100,
        drop_items=[
            Equipment(
                id="dark_blade",
                name="黑暗之刃",
                type=EquipmentType.WEAPON,
                description="被黑暗力量侵蚀的神秘武器。",
                stats_bonus=Stats(strength=18, intelligence=5),
                required_level=7,
                rarity="rare",
                value=500
            )
        ],
        drop_chance=[0.2],
        position=(0, 0)
    )
    
    dragon_lord = Monster(
        id="dragon_lord",
        name="龙领主",
        level=10,
        stats=Stats(strength=40, agility=20, intelligence=15, vitality=35, luck=15),
        exp_reward=500,
        gold_reward=300,
        drop_items=[
            Equipment(
                id="dragon_sword",
                name="龙之剑",
                type=EquipmentType.WEAPON,
                description="传说中龙领主使用的神器级武器。",
                stats_bonus=Stats(strength=30, agility=10, luck=10),
                required_level=10,
                rarity="legendary",
                value=2000
            ),
            Equipment(
                id="dragon_armor",
                name="龙鳞甲",
                type=EquipmentType.ARMOR,
                description="由龙鳞打造的传奇护甲。",
                stats_bonus=Stats(vitality=25, strength=10),
                required_level=10,
                rarity="legendary",
                value=1800
            )
        ],
        drop_chance=[0.5, 0.4],
        position=(0, 0)
    )
    
    return {
        "slime": slime,
        "goblin": goblin,
        "wolf": wolf,
        "orc": orc,
        "skeleton": skeleton,
        "dark_knight": dark_knight,
        "dragon_lord": dragon_lord
    }


def create_quests() -> dict:
    forest_clear = Quest(
        id="forest_clear",
        name="清除森林",
        description="村长请求你清除森林中的怪物，让村民能够安全出行。",
        objective="击败5只森林中的怪物",
        target_progress=5,
        exp_reward=200,
        gold_reward=100,
        item_reward=Equipment(
            id="village_blade",
            name="村之剑",
            type=EquipmentType.WEAPON,
            description="村长赠送给勇者的纪念剑。",
            stats_bonus=Stats(strength=8, luck=5),
            required_level=2,
            rarity="uncommon",
            value=120
        )
    )
    
    mountain_challenge = Quest(
        id="mountain_challenge",
        name="山脉挑战",
        description="穿越危险的山脉，击败兽人部落的首领。",
        objective="击败山脉中的兽人首领",
        target_progress=1,
        exp_reward=300,
        gold_reward=200
    )
    
    dungeon_explore = Quest(
        id="dungeon_explore",
        name="地牢探索",
        description="深入黑暗地牢，清除不死生物的威胁。",
        objective="击败地牢中的所有骷髅战士",
        target_progress=3,
        exp_reward=400,
        gold_reward=250
    )
    
    final_showdown = Quest(
        id="final_showdown",
        name="最终决战",
        description="前往龙巢，击败龙领主，拯救整个王国！",
        objective="击败龙领主",
        target_progress=1,
        exp_reward=1000,
        gold_reward=500
    )
    
    return {
        "forest_clear": forest_clear,
        "mountain_challenge": mountain_challenge,
        "dungeon_explore": dungeon_explore,
        "final_showdown": final_showdown
    }


def create_levels() -> list:
    npcs = create_npcs()
    monsters = create_monsters()
    
    level1 = Level(
        id=1,
        name="和平村",
        description="你的冒险从这里开始。与村民对话，了解村庄的危机。",
        background_color=(80, 120, 80),
        npcs=[npcs["elder"], npcs["merchant"], npcs["healer"]],
        monsters=[],
        start_position=(100, 400),
        exit_position=(700, 400),
        next_level_id=2,
        is_boss_level=False,
        unlocked=True
    )
    
    level2 = Level(
        id=2,
        name="幽暗森林",
        description="充满危险的森林，各种怪物出没其中。小心前行！",
        background_color=(40, 80, 40),
        npcs=[],
        monsters=[
            monsters["slime"],
            monsters["goblin"],
            monsters["wolf"]
        ],
        start_position=(100, 400),
        exit_position=(700, 400),
        next_level_id=3,
        is_boss_level=False,
        unlocked=False
    )
    
    level3 = Level(
        id=3,
        name="险峻山脉",
        description="高耸入云的山脉，兽人的领地。准备好战斗吧！",
        background_color=(100, 80, 60),
        npcs=[],
        monsters=[
            monsters["goblin"],
            monsters["orc"],
            monsters["wolf"]
        ],
        start_position=(100, 400),
        exit_position=(700, 400),
        next_level_id=4,
        is_boss_level=False,
        unlocked=False
    )
    
    level4 = Level(
        id=4,
        name="黑暗地牢",
        description="阴森恐怖的地牢，不死生物的巢穴。",
        background_color=(30, 30, 40),
        npcs=[],
        monsters=[
            monsters["skeleton"],
            monsters["dark_knight"]
        ],
        start_position=(100, 400),
        exit_position=(700, 400),
        next_level_id=5,
        is_boss_level=False,
        unlocked=False
    )
    
    level5 = Level(
        id=5,
        name="龙巢穴",
        description="传说中的龙领主所在地。这是最终的决战！",
        background_color=(80, 20, 20),
        npcs=[],
        monsters=[
            monsters["dark_knight"],
            monsters["dragon_lord"]
        ],
        start_position=(100, 400),
        exit_position=None,
        next_level_id=None,
        is_boss_level=True,
        unlocked=False
    )
    
    return [level1, level2, level3, level4, level5]


def create_dialogues() -> dict:
    intro_dialogue = DialogueTree(
        id="intro",
        nodes={
            "start": DialogueNode(
                id="start",
                text="在遥远的东方大陆，有一个被群山环绕的小村庄——和平村。",
                speaker="旁白",
                is_fullscreen=True,
                next_node_id="node2"
            ),
            "node2": DialogueNode(
                id="node2",
                text="数百年来，村民们过着平静的生活。然而最近，森林中出现了大量的怪物...",
                speaker="旁白",
                is_fullscreen=True,
                next_node_id="node3"
            ),
            "node3": DialogueNode(
                id="node3",
                text="作为一名年轻的冒险者，你被村长召唤而来。你的任务是：清除怪物，拯救村庄！",
                speaker="旁白",
                is_fullscreen=True,
                next_node_id="node4"
            ),
            "node4": DialogueNode(
                id="node4",
                text="【新手提示】使用方向键或WASD移动，空格键攻击，E键与NPC对话，I键打开背包。",
                speaker="系统",
                is_fullscreen=True,
                next_node_id=None
            )
        },
        start_node_id="start"
    )
    
    village_dialogue = DialogueTree(
        id="village_elder",
        nodes={
            "start": DialogueNode(
                id="start",
                text="勇者啊，感谢你能来帮助我们！",
                speaker="村长",
                is_fullscreen=False,
                next_node_id="node2"
            ),
            "node2": DialogueNode(
                id="node2",
                text="最近森林里出现了很多怪物，村民们都不敢出门了。你能帮我们清除这些怪物吗？",
                speaker="村长",
                is_fullscreen=False,
                next_node_id="node3"
            ),
            "node3": DialogueNode(
                id="node3",
                text="当然可以，村长！我会尽我所能保护村庄。",
                speaker="勇者",
                is_fullscreen=False,
                next_node_id="node4"
            ),
            "node4": DialogueNode(
                id="node4",
                text="太好了！击败5只森林中的怪物后回来告诉我。我会给你丰厚的奖励！",
                speaker="村长",
                is_fullscreen=False,
                next_node_id=None
            )
        },
        start_node_id="start"
    )
    
    merchant_dialogue = DialogueTree(
        id="merchant",
        nodes={
            "start": DialogueNode(
                id="start",
                text="欢迎光临！我这里有最好的装备，看看有什么需要的吗？",
                speaker="商人",
                is_fullscreen=False,
                next_node_id="node2"
            ),
            "node2": DialogueNode(
                id="node2",
                text="钢剑 - 200金币 | 锁子甲 - 180金币 | 幸运戒指 - 150金币",
                speaker="商人",
                is_fullscreen=False,
                choices=[
                    {"text": "购买钢剑", "next": "buy_sword"},
                    {"text": "购买锁子甲", "next": "buy_armor"},
                    {"text": "购买幸运戒指", "next": "buy_ring"},
                    {"text": "离开", "next": "leave"}
                ]
            ),
            "buy_sword": DialogueNode(
                id="buy_sword",
                text="好眼光！这把钢剑锋利无比，非常适合你！",
                speaker="商人",
                is_fullscreen=False,
                next_node_id="leave"
            ),
            "buy_armor": DialogueNode(
                id="buy_armor",
                text="明智的选择！这件锁子甲能保护你免受伤害。",
                speaker="商人",
                is_fullscreen=False,
                next_node_id="leave"
            ),
            "buy_ring": DialogueNode(
                id="buy_ring",
                text="幸运戒指能带来好运，祝你冒险顺利！",
                speaker="商人",
                is_fullscreen=False,
                next_node_id="leave"
            ),
            "leave": DialogueNode(
                id="leave",
                text="感谢惠顾！欢迎下次光临！",
                speaker="商人",
                is_fullscreen=False,
                next_node_id=None
            )
        },
        start_node_id="start"
    )
    
    healer_dialogue = DialogueTree(
        id="healer",
        nodes={
            "start": DialogueNode(
                id="start",
                text="需要治疗吗？我可以恢复你的HP和MP。",
                speaker="治疗师",
                is_fullscreen=False,
                choices=[
                    {"text": "是的，请治疗我", "next": "heal"},
                    {"text": "不用了，谢谢", "next": "leave"}
                ]
            ),
            "heal": DialogueNode(
                id="heal",
                text="你的HP和MP已经完全恢复了！继续你的冒险吧！",
                speaker="治疗师",
                is_fullscreen=False,
                next_node_id=None
            ),
            "leave": DialogueNode(
                id="leave",
                text="好的，保重身体！如果需要治疗，随时来找我。",
                speaker="治疗师",
                is_fullscreen=False,
                next_node_id=None
            )
        },
        start_node_id="start"
    )
    
    victory_dialogue = DialogueTree(
        id="victory",
        nodes={
            "start": DialogueNode(
                id="start",
                text="龙领主发出最后一声咆哮，轰然倒地...",
                speaker="旁白",
                is_fullscreen=True,
                next_node_id="node2"
            ),
            "node2": DialogueNode(
                id="node2",
                text="你击败了龙领主！整个王国恢复了和平！",
                speaker="旁白",
                is_fullscreen=True,
                next_node_id="node3"
            ),
            "node3": DialogueNode(
                id="node3",
                text="村民们欢呼雀跃，你成为了传说中的英雄！",
                speaker="旁白",
                is_fullscreen=True,
                next_node_id="node4"
            ),
            "node4": DialogueNode(
                id="node4",
                text="感谢你游玩《勇者传说》！游戏结束。",
                speaker="系统",
                is_fullscreen=True,
                next_node_id=None
            )
        },
        start_node_id="start"
    )
    
    return {
        "intro": intro_dialogue,
        "village_elder": village_dialogue,
        "merchant": merchant_dialogue,
        "healer": healer_dialogue,
        "victory": victory_dialogue
    }


def create_stories() -> list:
    intro_story = Story(
        id="intro",
        title="勇者的开始",
        content=[
            "在遥远的东方大陆，有一个被群山环绕的小村庄——和平村。",
            "数百年来，村民们过着平静的生活。",
            "然而最近，森林中出现了大量的怪物，村民们的生活受到了严重威胁。",
            "作为一名年轻的冒险者，你被村长召唤而来。",
            "你的任务是：清除怪物，拯救村庄！",
            "冒险，现在开始！"
        ],
        is_intro=True,
        trigger_level=1
    )
    
    forest_story = Story(
        id="forest",
        title="进入森林",
        content=[
            "你踏入了幽暗森林。",
            "这里的空气充满了危险的气息。",
            "史莱姆、哥布林、森林狼...它们都是你的敌人。",
            "小心前行，击败它们，积累经验，变得更强！"
        ],
        trigger_level=2
    )
    
    mountain_story = Story(
        id="mountain",
        title="山脉挑战",
        content=[
            "你来到了险峻的山脉。",
            "这里是兽人的领地，它们比森林中的怪物更加强大。",
            "兽人首领正在前方等待着你。",
            "准备好迎接挑战了吗？"
        ],
        trigger_level=3
    )
    
    dungeon_story = Story(
        id="dungeon",
        title="黑暗地牢",
        content=[
            "你进入了黑暗地牢。",
            "这里阴森恐怖，不死生物在黑暗中潜伏。",
            "骷髅战士、黑暗骑士...它们曾经也是人类。",
            "结束它们的痛苦，继续你的旅程。"
        ],
        trigger_level=4
    )
    
    final_story = Story(
        id="final",
        title="最终决战",
        content=[
            "你终于来到了龙巢穴。",
            "传说中的龙领主就在前方。",
            "这是你旅程的终点，也是最终的决战。",
            "击败龙领主，拯救整个王国！",
            "勇者，你的传说将被永远铭记！"
        ],
        trigger_level=5
    )
    
    return [intro_story, forest_story, mountain_story, dungeon_story, final_story]
