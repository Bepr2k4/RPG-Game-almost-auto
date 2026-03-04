# d:\testSomething\monster\generation.py
import random
from collections import defaultdict
from utils.helper import roll_chance
from utils.display import slow_print, BRIGHT_YELLOW, RESET, BRIGHT_RED, DIM


MONSTER_FIRST = ["Ny","Thra","Xo","Mal","Um","Kra","Vor","Zel","Gh","Ith"]
MONSTER_LAST = ["gor","thul","nax","drix","moth","rahn","vex","hul","oss","'oth"]
FORMS = ["khối vô định hình","thể khổng lồ nhiều mắt","nấm quằn quại","xác cơ khí",
         "bóng trống rỗng","tượng chảy máu","quái thủy tinh","vật thể siêu thực"]
TYPES = ["Eldritch","Necrotic","Abyssal","Void","Fungal","Mechanical","Frozen","Electric"]

# --- Dữ liệu mới cho Lore và ASCII ---

MONSTER_LORE = {
    "Eldritch": ["Ta đến từ nơi các vì sao đã chết...", "Thực tại chỉ là một tấm màn mỏng.", "Đôi mắt của ngươi sẽ sớm thấy những điều không thể thấy."],
    "Necrotic": ["Cái chết không phải là kết thúc.", "Ta đã từng là con người, trước khi sự sống phản bội ta.", "Sự ấm áp của ngươi... thật khó chịu."],
    "Abyssal": ["Bóng tối dưới đáy biển sâu thẳm gọi tên ngươi.", "Ánh sáng không thể chạm tới nơi đây.", "Hãy chìm vào quên lãng."],
    "Void": ["Sự trống rỗng sẽ nuốt chửng tất cả.", "Ta là tiếng vọng của hư vô.", "Không có gì là thật cả."],
    "Fungal": ["Tất cả rồi sẽ trở thành một.", "Hãy để bào tử của ta giải thoát cho ngươi.", "Sự mục rữa là một dạng của sự sống."],
    "Mechanical": ["Thịt xương là yếu đuối.", "Logic của ta là tuyệt đối.", "Bánh răng của định mệnh đang nghiền nát ngươi."],
    "Frozen": ["Cái lạnh vĩnh hằng sẽ thanh tẩy mọi thứ.", "Trái tim ta đã ngừng đập từ lâu.", "Sự tĩnh lặng của băng giá là hoàn hảo."],
    "Electric": ["Cơn bão không bao giờ ngừng.", "Năng lượng thuần khiết không bị ràng buộc bởi thể xác.", "Một tia chớp là đủ để xóa sổ ngươi."]
}

MONSTER_ASCII = {
    "khối vô định hình": {
        "full_hp": [
            "  /----\\\n ( o  o )\n  \\ -- /\n   `--´"
        ],
        "damaged_hp": [
            "  /----\\\n ( o  O )\n  \\ -~ /\n   `--´"
        ],
        "low_hp": [
            "  /----\\\n ( >  < )\n  \\ vv /\n   `--´"
        ]
    },
    "thể khổng lồ nhiều mắt": {
        "full_hp": [
            "  (o)  \n (o o o)\n(o o o o)\n (o o o)"
        ],
        "damaged_hp": [
            "  (o)  \n (o O o)\n(o o O o)\n (o O o)"
        ],
        "low_hp": [
            "  (o)  \n (> < o)\n(o > < o)\n (> < o)"
        ]
    },
    "nấm quằn quại": {
        "full_hp": [
            "   ___\n  /   \\\n (  o  )\n /  _  \\\n/ /   \\ \\"
        ],
        "damaged_hp": [
            "   ___\n  / ~ \\\n (  o  )\n /  _  \\\n/ /   \\ \\"
        ],
        "low_hp": [
            "   ___\n  /   \\\n (  >  )\n /  ~  \\\n/ /   \\ \\"
        ]
    },
    "xác cơ khí": {
        "full_hp": [
            "  [o o]\n --| |--\n   | |\n  /   \\"
        ],
        "damaged_hp": [
            "  [o O]\n --| |--\n   | |\n  / ~ \\"
        ],
        "low_hp": [
            "  [x x]\n --|~|--\n   | |\n  /   \\"
        ]
    }
    # Thêm các hình dạng khác nếu muốn
}

# ABILITIES now include an effect_tag for dynamic naming/description
ABILITIES = [ # (effect_tag, base_name_hint, base_desc_hint, is_bloodline_skill)
    ('reduce_atk', "Hút Linh Hồn", "làm giảm lực tấn công của người chơi", False),
    ('dot_bleed', "Bào Tử Chảy Máu", "gây sát thương theo thời gian", True), # Bloodline skill
    ('stun_target', "Xé Thời Gian", "trì hoãn lượt kế tiếp của người chơi", False),
    ('physical_damage', "Bạo Kích Linh Hồn", "gây sát thương trực tiếp, bỏ qua phòng thủ", False),
    ('armor_shred', "Chạm Ăn Mòn", "giảm phòng thủ của người chơi", False),
    ('fear', "Thì Thầm Đêm", "làm rối trí người chơi, đôi khi buộc thực hiện hành động sai", False),
    ('aoe_damage', "Cơn Thịnh Nộ", "gây sát thương cho tất cả kẻ địch", False),
    ('aoe_debuff', "Làm Yếu", "giảm sức tấn công và phòng thủ của tất cả kẻ địch", False),
    ('self_buff_atk_def', "Tăng Cường", "tăng sức tấn công và phòng thủ của bản thân", False),
    ('dot_burn', "Bỏng Rát", "gây hiệu ứng bỏng lên kẻ địch", True), # Bloodline skill
    ('suicidal_aoe', "Tự Hủy", "gây sát thương lớn cho tất cả kẻ địch và tự chết", False),
    ('shadow_curse', "Ám Ảnh Hư Không", "gây sát thương hắc ám và nguyền rủa kẻ địch", True), # Bloodline skill
    ('paralyze', "Lôi Thần Kích", "gây sát thương điện và có khả năng làm tê liệt", True), # Bloodline skill
    ('revive_unlimited', "Hồi Sinh Vĩnh Cửu", "có khả năng hồi sinh sau khi chết", True), # Bloodline skill
    ('flee', "Bỏ Chạy", "quái vật tìm cách trốn thoát khỏi trận đấu", False),
    ('summon_minion', "Gọi Đệ", "triệu hồi một quái vật nhỏ hơn để hỗ trợ", False),
    # Thêm các kỹ năng Huyết Thống mới
    ('damage_reflection', "máu thù hận", "phản lại một phần sát thương", True),
    ('arcane_explosion', "dòng chảy bí ẩn", "có khả năng gây nổ năng lượng bí ẩn khi tấn công", True),
    ('blood_mark', "mắt ưng huyết lệ", "đánh dấu kẻ địch, khiến chúng nhận thêm sát thương", True),
    ('summon_revive', "giao ước bất diệt", "linh thú có khả năng tự hồi sinh", True),
    ('runic_detonation', "cổ ngữ huyết thệ", "khiến Cổ Ngữ phát nổ mạnh hơn", True),
]

# Boss abilities also need effect_tags
# NEW: Phân cấp kỹ năng Boss theo độ khó
BOSS_ABILITIES_TIER_1 = [ # Dành cho Hang Cổ
    ('self_buff_atk_def', "Tự Cường Hóa", "Tăng mạnh tấn công và phòng thủ trong vài lượt.", False),
    ('summon_minion', "Gọi Đệ Tử", "Triệu hồi 2 đệ tử yếu hơn để hỗ trợ.", False),
]
BOSS_ABILITIES_TIER_2 = [ # Dành cho Đảo Mộng
    ('lifesteal', "Hút Năng Lượng", "Gây sát thương và hồi máu cho bản thân.", True),
    ('aoe_damage', "Vụ Nổ Năng Lượng", "Gây sát thương diện rộng lên tất cả kẻ địch.", False),
]
BOSS_ABILITIES_TIER_3 = [ # Dành cho Cổng Trí Tuệ
    ('aoe_damage_dispel', "Trường Phá Vỡ", "Gây sát thương diện rộng và xóa bỏ hiệu ứng có lợi của kẻ địch.", False),
    ('marked_target', "Lời Nguyền Tận Thế", "Đánh dấu một mục tiêu, gây sát thương cực lớn sau vài lượt.", True),
    ('summon_elite_minion', "Triệu Hồi Tinh Anh", "Triệu hồi một đệ tử tinh anh mạnh mẽ hơn bình thường.", False),
]

BOSS_DESCRIPTIONS = {
    'Hang Cổ': "Kẻ Gác Hang Cổ, được tạo ra từ nấm mốc và máy móc, là thử thách đầu tiên cho lòng dũng cảm.",
    'Đảo Mộng': "Kẻ Gác Đảo Mộng, một thực thể từ hư không, canh giữ ranh giới giữa thực tại và cơn ác mộng.",
    'Cổng Trí Tuệ': "Kẻ Gác Cổng Trí Tuệ, một tạo vật băng giá, là bài kiểm tra cuối cùng về sức mạnh và ý chí.",
    'default': "Một thực thể cổ đại canh giữ nơi này."
}

# Combine all abilities for easy lookup
ALL_ABILITIES_DICT = {item[0]: (item[1], item[2], item[3]) for item in ABILITIES + BOSS_ABILITIES_TIER_1 + BOSS_ABILITIES_TIER_2 + BOSS_ABILITIES_TIER_3}


def generate_monster_name(mtype, form):
    """Generates a thematic monster name."""
    # This is a placeholder for a more complex name generator.
    # For now, we keep the old system but it can be expanded.
    return random.choice(MONSTER_FIRST)+random.choice(MONSTER_LAST)

def generate_monster_whisper(mtype, name, form, ability_name):
    """Generates a thematic whisper for the monster."""
    return random.choice(MONSTER_LORE.get(mtype, ["..."]))

def generate_monster_ability(monster_type):
    """Generates a monster ability, potentially biased by monster type."""
    possible_abilities = ABILITIES
    
    # Bias ability selection based on monster type
    if monster_type == "Eldritch":
        possible_abilities = [a for a in ABILITIES if a[0] in ['fear', 'physical_damage', 'aoe_damage']]
    elif monster_type == "Necrotic":
        possible_abilities = [a for a in ABILITIES if a[0] in ['dot_bleed', 'reduce_atk', 'summon_minion']]
    elif monster_type == "Mechanical":
        possible_abilities = [a for a in ABILITIES if a[0] in ['armor_shred', 'self_buff_atk_def', 'aoe_damage']]
    # Add more biases as needed

    if not possible_abilities: # Fallback
        possible_abilities = ABILITIES

    effect_tag, base_name_hint, base_desc_hint, is_bloodline_skill = random.choice(possible_abilities)
    
    # Generate a more unique name and description
    monster_ability_display_name = base_name_hint # SỬA LỖI: Chỉ sử dụng tên kỹ năng gốc
    ability_desc = base_desc_hint
    
    player_learnable_skill_name = base_name_hint
    return monster_ability_display_name, ability_desc, effect_tag, is_bloodline_skill, player_learnable_skill_name


def generate_monster(player_level=1, region=None, is_overleveled=False, is_elite_allowed=True, game_mode='farm'):
    # --- Logic tạo Quái vật Tinh Anh (Rare Monster) ---
    is_elite = False
    elite_prefix = ""
    elite_stat_mult = 1.0

    if is_overleveled:
        elite_prefix = "Vượt Giới"
        elite_stat_mult = 3.0 # Mạnh gấp 3 lần
        player_level += 10 # Cấp độ cao hơn hẳn
    elif is_elite_allowed and roll_chance(0.05): # 5% cơ hội gặp quái tinh anh (nếu được phép)
        is_elite = True
        elite_prefix = random.choice(["Cổ xưa", "Hắc ám", "Eldritch"])
        elite_stat_mult = 2.0 # Quái vật hiếm mạnh gấp đôi

    # Generate monster type and form
    form = random.choice(FORMS)
    if region and random.random() < 0.8: # 80% cơ hội ra quái theo chủ đề vùng
        mtype = random.choice(region['monster_types_bias'])
    else:
        mtype = random.choice(TYPES)

    # Generate monster name and ability
    name = generate_monster_name(mtype, form) # Use lore_generator
    ability_name, ability_desc, effect_tag, is_bloodline_skill, player_learnable_skill_name = generate_monster_ability(mtype)
    monster_skills = [{'name': 'attack', 'level': 1, 'xp': 0, 'effect_tag': 'attack'}]
    monster_skills.append({'name': ability_name, 'level': 1, 'xp': 0, 'effect_tag': effect_tag, 'is_bloodline_skill': is_bloodline_skill})

    # Chỉ số quái vật được điều chỉnh theo độ khó của vùng
    difficulty_mod = (region['difficulty_mod'] if region else 1.0) * elite_stat_mult
    base_hp = int((random.randint(50, 75) + player_level*12) * difficulty_mod)
    base_attack = int((random.randint(10, 15) + player_level*3) * difficulty_mod)
    base_defense = int((random.randint(4, 8) + player_level*1.5) * difficulty_mod)
    personality = random.choice(['Hiếu chiến', 'Nhát gan', 'Tinh ranh', 'Bình thường'])

    # --- BUFF QUÁI VẬT DỰA TRÊN CHẾ ĐỘ CHƠI ---
    if game_mode == 'farm':
        # Chế độ Farm: Tăng chỉ số cơ bản, giữ nguyên sự đơn giản
        base_hp = int(base_hp * 1.2) # Thêm 20% máu
        base_attack = int(base_attack * 1.3) # Thêm 30% sát thương
        slow_print(f"{DIM}[Chế độ Farm] Quái vật trở nên mạnh mẽ hơn!{RESET}")
    elif game_mode == 'conquest':
        # Chế độ Chinh phục: Thêm kỹ năng phụ và AI thông minh hơn
        slow_print(f"{BRIGHT_RED}[Chế độ Chinh phục] Quái vật trở nên hiểm độc và có thêm kỹ năng!{RESET}")
        # Thêm kỹ năng thứ hai
        second_ability_name, _, second_effect_tag, _, _ = generate_monster_ability(mtype)
        if second_effect_tag != effect_tag: # Đảm bảo 2 kỹ năng khác nhau
            monster_skills.append({'name': second_ability_name, 'level': 1, 'xp': 0, 'effect_tag': second_effect_tag, 'is_bloodline_skill': False})
        
        # Tăng khả năng xuất hiện các tính cách khó chịu
        if roll_chance(0.5):
            personality = random.choice(['Hiếu chiến', 'Tinh ranh'])

    # Chọn Lời thì thầm và ASCII
    whisper = generate_monster_whisper(mtype, name, form, ability_name) # Use lore_generator
    ascii_set = MONSTER_ASCII.get(form, MONSTER_ASCII["khối vô định hình"]) # Mặc định

    monster = {
        'level': player_level, # Thêm level cho quái vật
        'is_elite': is_elite, # Đánh dấu là quái vật hiếm
        'is_overleveled': is_overleveled, # Đánh dấu là quái vật vượt cấp
        'whisper': whisper, # Thêm lời thì thầm
        'ascii': ascii_set, # Thêm bộ ASCII
        'morale': { # Thêm chỉ số Morale cho quái vật
            'fear': random.uniform(0, 10),
            'madness': 0,
            'resolve': random.uniform(0, 5)
        },
        'tactics': defaultdict(int), # Ghi nhớ các hành động của người chơi
        # Tính XP thưởng dựa trên chỉ số của quái vật
        'xp_reward': int( (
            (base_hp / 10 + base_attack * 2 + base_defense) * 2.0 # Tăng gấp đôi EXP cơ bản
            * difficulty_mod
            * (1.5 if is_elite else 1.0) # Thưởng thêm 50% EXP cho quái tinh anh
            * (2.0 if is_overleveled else 1.0) # Thưởng thêm 100% EXP cho quái vượt cấp
            * (1.2 if is_bloodline_skill else 1.0) # Thưởng thêm 20% EXP nếu có kỹ năng huyết thống
        )
        ),
        'personality': personality,
        'name': f"{elite_prefix} {name}".strip(),
        'form':form,
        'type':mtype,
        'ability':ability_name, # Store generated name
        'ability_desc':ability_desc, # Store generated description
        'hp':base_hp,
        'max_hp':base_hp,
        'attack':base_attack,
        'base_attack':base_attack,
        'defense':base_defense,
        'base_defense':base_defense,
        'crit':0.05,
        'evasion':0.02, # Sửa lỗi: Thêm evasion
        'skills': monster_skills,  # Sử dụng bộ kỹ năng mới
        'bloodline_skill_to_learn': {'name': player_learnable_skill_name, 'effect_tag': effect_tag} if is_bloodline_skill else None,
        'mindset': { # Thêm thuộc tính tâm lý (hiện không dùng, có thể xóa)
            'fear': random.uniform(0.2, 0.5), # Mức độ sợ hãi (càng cao càng dễ bỏ chạy)
            'rage': 0.0, # Mức độ cuồng nộ (tăng khi HP thấp)
        },
        'status':{},
        'skill_cooldowns': {} # Thêm từ điển cooldown
    }
    return monster

def generate_boss(player_level, region):
    """Tạo ra một con Boss đặc biệt với 2 dạng."""
    difficulty_mod = region['difficulty_mod'] if region else 1.0
    boss_level = player_level + 5 # Boss luôn mạnh hơn

    # Dạng 1: Trâu bò, phòng thủ cao
    form1_hp = int((200 + boss_level * 20) * difficulty_mod)
    form1_attack = int((25 + boss_level * 3) * difficulty_mod)
    form1_defense = int((20 + boss_level * 2) * difficulty_mod)

    # Dạng 2: Hiếu chiến, tấn công cao
    form2_hp = int((150 + boss_level * 15) * difficulty_mod)
    form2_attack = int((35 + boss_level * 4) * difficulty_mod)
    form2_defense = int((10 + boss_level * 1) * difficulty_mod)

    # --- Cân bằng Boss đầu game ---
    # Boss đầu tiên (Hang Cổ) sẽ chỉ có 1 dạng để người chơi làm quen
    num_forms = 1 if region and region.get('name') == 'Hang Cổ' else 2
    
    # Chọn bộ kỹ năng Boss dựa trên vùng đất
    if region['name'] == 'Hang Cổ':
        possible_abilities = BOSS_ABILITIES_TIER_1
    elif region['name'] == 'Đảo Mộng':
        possible_abilities = BOSS_ABILITIES_TIER_2
    else: # Cổng Trí Tuệ
        possible_abilities = BOSS_ABILITIES_TIER_3

    # Đảm bảo 2 dạng có kỹ năng khác nhau
    # Sửa lỗi: Đảm bảo possible_abilities không rỗng và chọn kỹ năng hợp lý
    if not possible_abilities: possible_abilities = ABILITIES # Fallback to generic abilities
    form1_ability_choice = random.choice(possible_abilities) 
    form2_ability_pool = [a for a in possible_abilities if a != form1_ability_choice]
    if not form2_ability_pool: form2_ability_pool = ABILITIES # Fallback to generic abilities
    form2_ability_choice = random.choice(form2_ability_pool)

    form1_effect_tag, form1_base_name, form1_base_desc, form1_is_bloodline = form1_ability_choice
    form1_ability_name = form1_base_name # SỬA LỖI: Chỉ dùng tên gốc
    form1_ability_desc = form1_base_desc
    form1_skills = [{'name': 'attack', 'level': 1, 'xp': 0, 'effect_tag': 'attack'}, {'name': form1_ability_name, 'level': 1, 'xp': 0, 'effect_tag': form1_effect_tag, 'is_bloodline_skill': form1_is_bloodline}]
    
    form2_effect_tag, form2_base_name, form2_base_desc, form2_is_bloodline = form2_ability_choice
    form2_ability_name = form2_base_name # SỬA LỖI: Chỉ dùng tên gốc
    form2_ability_desc = form2_base_desc
    form2_skills = [{'name': 'attack', 'level': 1, 'xp': 0, 'effect_tag': 'attack'}, {'name': form2_ability_name, 'level': 1, 'xp': 0, 'effect_tag': form2_effect_tag, 'is_bloodline_skill': form2_is_bloodline}]
    
    boss_name = f"Kẻ Gác {region['name']}"
    boss_whisper = random.choice(MONSTER_LORE.get("Eldritch", ["..."]))
    boss_description = BOSS_DESCRIPTIONS.get(region['name'], BOSS_DESCRIPTIONS['default'])
    
    # --- Hệ thống Giai đoạn (Phase) Mới ---
    phases = [
        { # Phase 1: Luôn có
            'threshold': 1.0, # Bắt đầu từ 100% HP
            'name': boss_name,
            'hp': form1_hp, 'max_hp': form1_hp,
            'attack': form1_attack, 'base_attack': form1_attack,
            'defense': form1_defense, 'base_defense': form1_defense,
            'ability': form1_ability_name, 'ability_desc': form1_ability_desc,
            'skills': form1_skills, # Sửa lỗi: Thêm skills
            'morale': {'fear': 0, 'madness': 0, 'resolve': 10},
        }
    ]
    if num_forms > 1: # Chỉ các boss khó mới có giai đoạn 2
        phase_2_data = {
            'threshold': 0.6, # Kích hoạt khi HP dưới 60%
            'name': f"{boss_name} (Dạng 2)",
            'hp': form2_hp, 'max_hp': form2_hp, # HP của giai đoạn này, không phải tổng
            'attack': form2_attack, 'base_attack': form2_attack,
            'defense': form2_defense, 'base_defense': form2_defense,
            'ability': form2_ability_name, 'ability_desc': form2_ability_desc,
            'skills': form2_skills, # Sửa lỗi: Thêm skills
            'morale': {'fear': 0, 'madness': 0, 'resolve': 15}, # Trở nên kiên định hơn
        }
        # Thêm Kỹ năng Giai đoạn đặc biệt
        if region['name'] == 'Đảo Mộng':
            phase_2_data['phase_skill'] = {'name': 'Miền Ác Mộng', 'desc': 'Không gian bị bóp méo, giảm 50% hiệu quả hồi máu và tăng khả năng gây Sợ hãi!'}
        elif region['name'] == 'Cổng Trí Tuệ':
            phase_2_data['phase_skill'] = {'name': 'Trường Cổ Ngữ Băng Giá', 'desc': 'Một cơn bão băng giá bao trùm, gây sát thương mỗi lượt!'}
        
        phases.append(phase_2_data)

    boss_form = 'Thực Thể Cổ Đại'
    boss = {
        'name': boss_name,
        'type': 'Legendary',
        'description': boss_description,
        'form': boss_form,
        'is_boss': True,
        'personality': 'Hiếu chiến',
        'xp_reward': int(sum(p.get('max_hp', 0) for p in phases) / 10 * difficulty_mod),
        'phases': phases,
        'current_phase': 0, # Bắt đầu từ giai đoạn 0
        'status': {}, 'summons': [],
        'tactics': defaultdict(int), # Thêm tactics cho Boss
        'whisper': boss_whisper, # Boss có lời thì thầm
        'ascii': MONSTER_ASCII.get(boss_form, MONSTER_ASCII["khối vô định hình"]), # Chọn ASCII theo form,
        'skill_cooldowns': {} # Thêm từ điển cooldown
    }
    # Hợp nhất các chỉ số của dạng hiện tại vào đối tượng boss chính
    boss.update(boss['phases'][boss['current_phase']])
    return boss

def generate_hero_hunter(player_level, region): # NEW function
    """Generates a special 'Hero Hunter' mini-boss."""
    difficulty_mod = region['difficulty_mod'] if region else 1.0
    hunter_level = player_level + random.randint(2, 4) # Slightly stronger than player

    # Hero Hunter will be a specific type, e.g., 'Mechanical' or 'Eldritch'
    hunter_type = random.choice(["Mechanical", "Eldritch", "Necrotic"])
    hunter_form = random.choice(FORMS)

    name = generate_monster_name(hunter_type, hunter_form)
    
    # Hero Hunter abilities are biased to counter players
    possible_abilities = [a for a in ABILITIES if a[0] in ['reduce_atk', 'armor_shred', 'stun_target', 'aoe_damage', 'fear']]
    if not possible_abilities: possible_abilities = ABILITIES # Fallback

    effect_tag, base_name_hint, base_desc_hint, is_bloodline_skill = random.choice(possible_abilities)
    monster_ability_display_name = f"Thợ Săn {base_name_hint}"
    ability_desc = base_desc_hint

    base_hp = int((150 + hunter_level * 15) * difficulty_mod * 1.5) # Extra HP
    base_attack = int((20 + hunter_level * 3) * difficulty_mod * 1.2) # Extra ATK
    base_defense = int((10 + hunter_level * 2) * difficulty_mod * 1.2) # Extra DEF

    monster_skills = [{'name': 'attack', 'level': 1, 'xp': 0, 'effect_tag': 'attack'}]
    monster_skills.append({'name': monster_ability_display_name, 'level': 1, 'xp': 0, 'effect_tag': effect_tag, 'is_bloodline_skill': is_bloodline_skill})

    whisper = f"Ngươi nghĩ ngươi có thể trốn thoát khỏi ta, {name}?"
    ascii_set = MONSTER_ASCII.get(hunter_form, MONSTER_ASCII["khối vô định hình"])

    monster = {
        'level': hunter_level,
        'is_elite': True, # Treat as elite for higher rewards
        'is_overleveled': False, # Not technically overleveled, but a specific threat
        'whisper': whisper,
        'ascii': ascii_set,
        'morale': {
            'fear': 0, 'madness': 0, 'resolve': 15 # Hunter is resolute
        },
        'tactics': defaultdict(int),
        'xp_reward': int((base_hp / 10 + base_attack * 2 + base_defense) * difficulty_mod * 1.5), # High XP
        'personality': 'Hiếu chiến', # Always aggressive
        'name': f"Thợ Săn Anh Hùng {name}", 'form': hunter_form,
        'type': hunter_type, 'ability': monster_ability_display_name, 'ability_desc': ability_desc,
        'hp': base_hp, 'max_hp': base_hp, 'attack': base_attack, 'base_attack': base_attack,
        'defense': base_defense, 'base_defense': base_defense, 'crit': 0.1, 'evasion': 0.05,
        'skills': monster_skills, 'bloodline_skill_to_learn': {'name': base_name_hint, 'effect_tag': effect_tag} if is_bloodline_skill else None,
        'mindset': {'fear': 0.0, 'rage': 0.5}, 'status':{},
        'skill_cooldowns': {} # Thêm từ điển cooldown
    }
    return monster