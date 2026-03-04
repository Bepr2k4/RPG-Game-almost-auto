import random
from collections import deque
from utils.display import BRIGHT_YELLOW, RESET, BRIGHT_MAGENTA, BRIGHT_CYAN, slow_print
from utils.helper import roll_chance

PLAYER_CLASSES = {
    'Chiến binh': {
        'description': "Bậc thầy phòng ngự, sống sót nhờ lượng máu và giáp vượt trội.",
        'base_stats': {'hp':130,'attack':22,'defense':15,'crit':0.05,'evasion':0.07, 'block_chance': 0.20, 'rage_power': 1.0},
        'growth':{'hp':22,'attack':3,'defense':5,'crit':0.005,'evasion':0.006, 'block_chance': 0.03, 'rage_power': 0.02},
        'initial_skills':['Khiên Kích', 'Tư Thế Phòng Thủ', 'Khiên Phản Công', 'Liều Mạng']
    },
    'Pháp sư': {
        'description': "Pháo đài di động, gây sát thương phép cực lớn nhưng mỏng manh.",
        'base_stats': {'hp':100,'attack':28,'defense':5,'crit':0.1,'evasion':0.12, 'magic_amplification': 1.30, 'mana': 150, 'arcane_mastery': 1.0},
        'growth':{'hp':12,'attack':6,'defense':1,'crit':0.01,'evasion':0.015, 'magic_amplification': 0.08, 'mana': 20, 'arcane_mastery': 0.03},
        'initial_skills':['Tia Năng Lượng', 'Cầu Lửa', 'Băng Giá', 'Tụ Năng Lượng', 'Khiên Năng Lượng', 'Trí Tuệ Cổ Thuật', 'Dòng Chảy Bùng Nổ']
    },
    'Sát thủ': {
        'description': "Thích khách thoắt ẩn thoắt hiện, kết liễu kẻ địch bằng những đòn chí mạng từ bóng tối.",
        'base_stats': {'hp':95,'attack':22,'defense':7,'crit':0.30,'evasion':0.22, 'crit_damage': 1.8, 'mana': 50, 'shadow_affinity': 1.0},
        'growth':{'hp':11,'attack':4,'defense':1,'crit':0.04,'evasion':0.035, 'crit_damage': 0.06, 'mana': 5, 'shadow_affinity': 0.025},
        'initial_skills':['Liên Hoàn Kích', 'Kết Liễu', 'Ẩn Thân', 'Bóng Ma Hút Máu', 'Phi Tiêu Độc', 'Nhìn Thấu Điểm Yếu']
    },
    'Cung Thủ': {
        'description': "Xạ thủ tầm xa, gây sát thương ổn định và có khả năng xuyên thủng giáp.",
        'core_mechanic': "Tập Trung: Tự động tích lũy điểm Tập Trung mỗi lượt, dùng để cường hóa các kỹ năng bắn cung.",
        'base_stats': {'hp':95,'attack':25,'defense':6,'crit':0.25,'evasion':0.16, 'armor_penetration': 0.20, 'crit_damage': 1.7, 'mana': 60, 'precision': 1.0},
        'growth':{'hp':11,'attack':4,'defense':1,'crit':0.03,'evasion':0.025, 'armor_penetration': 0.04, 'crit_damage': 0.06, 'mana': 6, 'precision': 0.03},
        'initial_skills':['Mũi Tên Đánh Dấu', 'Tên Xuyên Phá', 'Mưa Tên', 'Cú Nhảy Về Phía Sau'],
        # Xóa bỏ ai_rules cũ, sẽ được thay thế bằng hệ thống ai_logic.py
    },
    'Mục sư': {
        'description': "Người ban phước, vừa có khả năng hồi phục mạnh mẽ, vừa có thể trừng phạt kẻ thù.",
        'base_stats': {'hp':115,'attack':20,'defense':11,'crit':0.05,'evasion':0.08, 'healing_power': 40, 'mana': 120, 'divinity': 1.0},
        'growth':{'hp':16,'attack':3,'defense':2,'crit':0.005,'evasion':0.008, 'healing_power': 8, 'mana': 12, 'divinity': 0.02},
        'initial_skills':['Chữa Lành', 'Thánh Quang Trừng Phạt', 'Thánh Quang Phán Xét', 'Khiên Ánh Sáng'] # Đã có combo Phán Quyết Thiêng Liêng
    },
    'Triệu hồi sư': {
        'description': "Bậc thầy triệu hồi, dựa vào sức mạnh của các linh thú để chiến đấu.",
        'base_stats': {'hp':90,'attack':18,'defense':6,'crit':0.05,'evasion':0.10, 'summoning_power': 45, 'mana': 130, 'pact_strength': 1.0},
        'growth':{'hp':10,'attack':2,'defense':1,'crit':0.01,'evasion':0.012, 'summoning_power': 9, 'mana': 13, 'pact_strength': 0.015},
        'initial_skills':['Triệu Hồi Linh Thú', 'Hồi Sinh Linh Thú', 'Roi Linh Hồn', 'Linh Thú Cuồng Nộ', 'Liên Kết Sự Sống', 'Chỉ Huy Linh Thú']
    },
    'Nhà Nguyền Rủa': {
        'description': "Kẻ gieo rắc bệnh tật, rút cạn sinh lực của kẻ địch bằng các lời nguyền.",
        'base_stats': {'hp':120,'attack':22,'defense':9,'crit':0.1,'evasion':0.11, 'debuff_potency': 1.30, 'mana': 110, 'curse_intensity': 1.0},
        'growth':{'hp':18,'attack':3.5,'defense':2,'crit':0.015,'evasion':0.013, 'debuff_potency': 0.09, 'mana': 11, 'curse_intensity': 0.035},
        'initial_skills':['Tia Năng Lượng Hắc Ám', 'Nguyền Rủa Chảy Máu', 'Nguyền Rủa Phân Rã', 'Lời Nguyền Suy Yếu', 'Bùng Nổ Nguyền Rủa', 'Hấp Thụ Sinh Lực', 'Kích Nổ Suy Yếu'] # Đã có combo Giam Cầm Linh Hồn
    },
    'Chiến Binh Cổ Ngữ': {
        'description': "Chiến binh thần bí, tích tụ năng lượng cổ ngữ để tung ra những đòn hủy diệt.",
        'core_mechanic': "Khắc Cổ Ngữ: Tích tụ Cổ Ngữ từ đòn đánh, kỹ năng và cả khi né tránh đòn tấn công của địch.",
        'base_stats': {'hp':125,'attack':26,'defense':13,'crit':0.1,'evasion':0.10, 'rune_charge_speed': 1.3, 'rune_attunement': 1.0},
        'growth':{'hp':20,'attack':4.5,'defense':2,'crit':0.01,'evasion':0.012, 'rune_charge_speed': 0.04, 'rune_attunement': 0.02},
        'initial_skills':['Tốc Chiến', 'Cổ Ngữ Hấp Thụ', 'Giải Phóng Cổ Ngữ', 'Cường Hóa Cổ Ngữ'], # Đã có combo Cổ Ngữ Quá Tải
    },
}

# Cấu trúc mới để nhóm các lớp nhân vật theo vai trò
CLASS_ARCHETYPES = {
    "Đỡ Đòn / Cận Chiến": ["Chiến binh", "Chiến Binh Cổ Ngữ"],
    "Gây Sát Thương Phép": ["Pháp sư", "Nhà Nguyền Rủa"],
    "Gây Sát Thương Vật Lý": ["Sát thủ", "Cung Thủ"],
    "Hỗ Trợ / Đa Dụng": ["Mục sư", "Triệu hồi sư"],
}

def get_xp_for_level(level):
    """
    Tính toán lượng XP cần thiết để lên cấp tiếp theo bằng công thức cong.
    Việc lên cấp sẽ nhanh ở đầu game và chậm dần về sau.
    """
    base_xp = 100
    exponent = 1.5
    # Công thức: base_xp * (level ^ exponent)
    return int(base_xp * (level ** exponent))

def gain_skill_xp(player: dict, skill_name: str, amount: int):
    """
    Hàm tập trung để cộng XP cho một kỹ năng và kiểm tra việc lên cấp.
    Hàm này đảm bảo tính nhất quán trên toàn bộ trò chơi.
    """
    from combat.combat_utils import level_up_skill # Import cục bộ để tránh phụ thuộc vòng tròn

    if not player or not skill_name or amount <= 0:
        return

    target_skill = None
    for skill in player.get('skills', []):
        if skill.get('name') == skill_name:
            target_skill = skill
            break

    if target_skill:
        target_skill['xp'] += amount
        # Chỉ hiển thị thông báo nếu lượng XP nhận được đáng kể (không phải từ mỗi lần dùng skill)
        message = None
        if amount > 1:
            message = f"{BRIGHT_CYAN}[KINH NGHIỆM] Kỹ năng '{skill_name}' nhận được {amount} XP!{RESET}"
        
        level_up_skill(player, skill_name) # Luôn kiểm tra lên cấp sau khi nhận XP
        return message

CLASS_EVOLUTIONS = {
    'Chiến binh': {
        'Kỵ Sĩ Bóng Đêm': {'bonus_hp': 50, 'bonus_attack': 15, 'new_skill': 'Hắc Kiếm',
                          'growth': {'hp': 20, 'attack': 4, 'defense': 4, 'crit': 0.007, 'evasion': 0.007, 'block_chance': 0.03, 'rage_power': 0.02}}, # Cân bằng hơn
        'Hộ Vệ Ánh Lửa': {'bonus_hp': 80, 'bonus_defense': 10, 'new_skill': 'Thánh Quang Hộ Thể',
                         'growth': {'hp': 25, 'attack': 2, 'defense': 6, 'crit': 0.005, 'evasion': 0.006, 'block_chance': 0.04, 'rage_power': 0.02}}, # Tăng cường phòng thủ
        'Đấu Sĩ Bão Táp': {'bonus_attack': 25, 'bonus_crit': 0.05, 'new_skill': 'Xung Phong Bão Táp',
                         'growth': {'hp': 18, 'attack': 5, 'defense': 3, 'crit': 0.01, 'evasion': 0.006, 'block_chance': 0.03, 'rage_power': 0.02}}, # Tăng cường tấn công
    },
    'Pháp sư': {
        'Đại Pháp Sư': {'bonus_hp': 40, 'bonus_attack': 20, 'new_skill': 'Bão Phép', 'description': "Sử dụng thành thạo các phép thuật nguyên tố, gây sát thương phép thuật trên diện rộng.",
                       'growth': {'hp': 14, 'attack': 7, 'defense': 1, 'crit': 0.01, 'evasion': 0.015, 'magic_amplification': 0.1, 'mana': 20, 'arcane_mastery': 0.03}}, # Tăng sát thương phép
        'Ảo Thuật Gia': {'bonus_evasion': 0.1, 'bonus_crit': 0.1, 'new_skill': 'Dịch Chuyển Tức Thời', 'description': "Bậc thầy dịch chuyển, có khả năng né tránh và gây sát thương chí mạng cao.",
                       'growth': {'hp': 10, 'attack': 5, 'defense': 1, 'crit': 0.015, 'evasion': 0.025, 'magic_amplification': 0.08, 'mana': 20, 'arcane_mastery': 0.03}}, # Tăng né tránh
    },
    'Sát thủ': {
        'Bóng Ma Đoạt Mệnh': {'bonus_attack': 20, 'bonus_crit': 0.1, 'new_skill': 'Đoạt Mệnh',
                           'description': "Tập trung vào sát thương chí mạng và khả năng kết liễu mục tiêu.", 'growth': {'hp': 12, 'attack': 5, 'defense': 1, 'crit': 0.05, 'evasion': 0.035, 'crit_damage': 0.08, 'mana': 5, 'shadow_affinity': 0.025}, 'new_skill': 'Ám Sát'},
        'Vũ Công Hư Không': {'bonus_evasion': 0.15, 'new_skill': 'Dịch Chuyển Sát Na',
                          'growth': {'hp': 10, 'attack': 4, 'defense': 1, 'crit': 0.04, 'evasion': 0.05, 'crit_damage': 0.06, 'mana': 5, 'shadow_affinity': 0.025}}, # Tăng tối đa né tránh
    },
    'Cung Thủ': {
        'Xạ Thủ Tinh Anh': {'bonus_attack': 15, 'bonus_crit': 0.05, 'new_skill': 'Phát Bắn Xuyên Tim',
                           'description': "Bậc thầy Tập Trung. Tăng giới hạn điểm Tập Trung lên 7 và tăng sát thương cộng thêm từ mỗi điểm.",
                           'growth': {'hp': 12, 'attack': 5, 'defense': 1, 'crit': 0.02, 'evasion': 0.025, 'armor_penetration': 0.05, 'crit_damage': 0.06, 'mana': 6, 'precision': 0.03}},
        'Du Hiệp Gió': {'bonus_hp': 40, 'bonus_evasion': 0.1, 'new_skill': 'Mũi Tên Gió',
                       'description': "Linh hoạt và đa dụng. Kỹ năng Mũi Tên Gió có khả năng làm chậm kẻ địch.",
                       'growth': {'hp': 14, 'attack': 3, 'defense': 2, 'crit': 0.01, 'evasion': 0.04, 'armor_penetration': 0.04, 'crit_damage': 0.06, 'mana': 6, 'precision': 0.03}},
    },
    'Mục sư': {
        'Thánh Sư': {'bonus_healing_power': 20, 'bonus_hp': 50, 'new_skill': 'Hồi Sinh Linh Thú',
                     'ai_rules': [
                         {'action': 'Thánh Khiên Toàn Năng', 'priority': 0.9, 'condition': lambda p, m: not 'shielded' in p.get('status', {}) and p['hp_percent'] < 0.8, 'desc': 'tạo khiên bảo vệ bản thân.'},
                         {'action': 'Thánh Phạt Hồi Sinh', 'priority': 0.8, 'condition': lambda p, m: p['hp_percent'] < 0.7, 'desc': 'vừa hồi máu vừa trừng phạt kẻ địch!'},
                         {'action': 'Chữa Lành', 'priority': 1.0, 'condition': lambda p, m: p['hp_percent'] < 0.9, 'desc': 'hồi máu cho bản thân hoặc đồng minh.'},
                     ]},
        'Chiến Mục': {'bonus_attack': 10, 'bonus_defense': 10, 'new_skill': 'Trừng Phạt Cao Cấp',
                     'ai_rules': [
                         {'action': 'Trừng Phạt Cao Cấp', 'priority': 1.0, 'condition': lambda p, m: p.get('faith', 0) >= 50, 'desc': 'tiêu thụ Niềm Tin để tung Trừng Phạt Cao Cấp!'},
                         {'action': 'Chữa Lành', 'priority': 0.8, 'condition': lambda p, m: p['hp_percent'] < 0.7, 'desc': 'hồi máu khi cần thiết.'},
                     ]},
                     },
    'Triệu hồi sư': {
        'Bậc Thầy Linh Thú': {'bonus_summoning_power': 25, 'new_skill': 'Linh Thú Cường Hóa',
                             'description': "Tăng cường sức mạnh cho các linh thú, có thể cường hóa vĩnh viễn một linh thú.",
                             'growth': {'hp': 10, 'attack': 1, 'defense': 2, 'crit': 0.01, 'evasion': 0.012, 'summoning_power': 12, 'mana': 13, 'pact_strength': 0.015}},
        'Kẻ Gọi Hồn': {'bonus_hp': 50, 'new_skill': 'Triệu Hồi Ảo Ảnh',
                       'description': "Triệu hồi một Ảo Ảnh từ cõi âm để thu hút hỏa lực và quấy nhiễu kẻ địch.",
                       'growth': {'hp': 15, 'attack': 1, 'defense': 3, 'crit': 0.01, 'evasion': 0.012, 'summoning_power': 6, 'mana': 13, 'pact_strength': 0.015}}, # Điều chỉnh growth một chút
    },
    'Nhà Nguyền Rủa': {
        'Bậc Thầy Nguyền Rủa': {'bonus_hp': 60, 'bonus_attack': 10, 'new_skill': 'Lời Nguyền Lan Tràn', 'description': "Gieo rắc lời nguyền lên nhiều mục tiêu cùng lúc, làm suy yếu kẻ địch trên diện rộng."},
        'Kẻ Gặt Hồn': {'bonus_attack': 20, 'bonus_crit': 0.05, 'new_skill': 'Gặt Hồn', 'description': "Trở thành một tử thần thực sự, có khả năng kết liễu ngay lập tức những kẻ địch yếu ớt và bị nguyền rủa."},
    },
    'Chiến Binh Cổ Ngữ': {
        'Người Bảo Hộ Cổ Ngữ': {'bonus_defense': 15, 'bonus_hp': 70, 'new_skill': 'Cổ Ngữ Hộ Thể', 'description': "Tập trung vào phòng thủ, tạo ra các vòng bảo vệ và phản lại sát thương.", 'growth': {'hp': 25, 'attack': 3.5, 'defense': 3, 'crit': 0.01, 'evasion': 0.015, 'rune_charge_speed': 0.04, 'rune_attunement': 0.02}},
        'Kẻ Cuồng Nộ Cổ Ngữ': {'bonus_attack': 25, 'new_skill': 'Bùng Nổ Cổ Ngữ', 'description': "Giải phóng sức mạnh hủy diệt của Cổ Ngữ, gây sát thương diện rộng và hiệu ứng khống chế.", 'growth': {'hp': 18, 'attack': 5.5, 'defense': 1, 'crit': 0.01, 'evasion': 0.01, 'rune_charge_speed': 0.05, 'rune_attunement': 0.02}}
    }
}

def get_base_class(evolved_class_name):
    """Tìm lớp nhân vật gốc từ tên lớp đã tiến hóa."""
    for base, evolutions in CLASS_EVOLUTIONS.items():
        if evolved_class_name in evolutions:
            return base
    return evolved_class_name # Trả về chính nó nếu không phải lớp tiến hóa

def create_initial_summons():
    """Tạo ra 3 linh thú đồng hành cố định cho Triệu hồi sư."""
    summons = [
        {
            'name': 'Gấu Tinh Linh',
            'class': 'Linh Thú Bảo Hộ',
            'level': 1, 'xp': 0,
            'hp': 100, 'max_hp': 100,
            'attack': 15, 'defense': 10,
            'base_attack': 15, 'base_defense': 10, 'skills': [{'name': 'Cào', 'level': 1, 'xp': 0}, {'name': 'Khiêu Khích', 'level': 1, 'xp': 0}],
            'status': {}, 'is_summon': True
        },
        {
            'name': 'Sói Tinh Linh',
            'class': 'Linh Thú Xung Kích',
            'level': 1, 'xp': 0,
            'hp': 80, 'max_hp': 80,
            'attack': 20, 'defense': 5,
            'base_attack': 20, 'base_defense': 5, 'skills': [{'name': 'Cắn Xé', 'level': 1, 'xp': 0}, {'name': 'Tăng Tốc', 'level': 1, 'xp': 0}],
            'status': {}, 'is_summon': True
        },
        {
            'name': 'Ưng Tinh Linh',
            'class': 'Linh Thú Nhanh Nhẹn',
            'level': 1, 'xp': 0,
            'hp': 70, 'max_hp': 70,
            'attack': 18, 'defense': 4,
            'base_attack': 18, 'base_defense': 4, 'crit': 0.15,'skills': [{'name': 'Mổ', 'level': 1, 'xp': 0}, {'name': 'Lao Tới', 'level': 1, 'xp': 0}],
            'status': {}, 'is_summon': True
        }
    ]
    return summons

def create_player(player_class, name='Người Hồn'):
    # ... (Nội dung hàm create_player giữ nguyên)
    c = PLAYER_CLASSES[player_class]
    base_stats = c['base_stats']
    # Chuyển đổi danh sách tên kỹ năng thành danh sách các đối tượng kỹ năng, đảm bảo có 'base_skill'
    initial_skills = [{
        'name': skill_name, 
        'level': 1, 
        'xp': 0,
        'evolution': None, # Tên nhánh đã tiến hóa
        'base_skill': skill_name # Tên kỹ năng gốc
    } for skill_name in c['initial_skills']]

    player_obj = {
        'name': name,
        'class': player_class,
        'level': 1,
        # Giới hạn số lượng linh thú có thể triệu hồi là 3.
        'max_summons': 3,
        'skill_history': deque(maxlen=3), # Theo dõi 3 kỹ năng gần nhất để kiểm tra combo
        'bloodline_skills': [], # Thêm danh sách kỹ năng Huyết Thống
        'focus_points': 0, # Thêm tài nguyên "Tập Trung" cho Cung Thủ
        # Khởi tạo các tài nguyên đặc trưng cho từng lớp
        'rage': 0,
        'combo_points': 1 if player_class == 'Sát thủ' else 0, # ĐỀ XUẤT: Sát thủ bắt đầu với 1 điểm combo
        'special_arrow': None, # Cho Cung Thủ
        'faith': 0, # Cho Mục sư        
        'rune_points': 0, # Cho Chiến Binh Cổ Ngữ
        'elemental_flow': {'element': None, 'stacks': 0}, # Cho Pháp sư
        'elemental_stacks': 0, # TÀI NGUYÊN MỚI CHO PHÁP SƯ
        'hp': base_stats['hp'],
        'morale': { # Hệ thống Cảm xúc & Ý chí
            'fear': 0,
            'madness': 0,
            'resolve': 5 # Bắt đầu với một chút ý chí
        },
        'mana': base_stats.get('mana', 0), # Chỉ có mana nếu được định nghĩa, mặc định là 0
        'max_mana': base_stats.get('mana', 0), # Chỉ có max_mana nếu được định nghĩa, mặc định là 0
        'mindset': {}, # Dành cho các đột biến tính cách trong tương lai
        'combat_memory': {}, # Thêm bộ nhớ chiến đấu
        'max_hp': base_stats['hp'],
        'stats_snapshot': {}, # Thêm để theo dõi tiến trình thử thách
        'base_attack': base_stats['attack'],
        'attack': base_stats['attack'],
        'base_defense': base_stats['defense'],
        'defense': base_stats['defense'],
        'crit': base_stats['crit'],
        'evasion': base_stats['evasion'],
        'skills':initial_skills,
        'inventory':[],
        'consumables': {}, # SỬA LỖI: Khởi tạo từ điển vật phẩm tiêu thụ
        'crit_damage': base_stats.get('crit_damage', 1.5), # Mặc định 150%
        'block_chance': base_stats.get('block_chance', 0),
        'magic_amplification': base_stats.get('magic_amplification', 1.0),
        'armor_penetration': base_stats.get('armor_penetration', 0),
        'debuff_potency': base_stats.get('debuff_potency', 1.0),
        'rune_charge_speed': base_stats.get('rune_charge_speed', 1.0),
        'equipment': { # Thêm ô trang bị
            # ... các ô trang bị khác
        },
        # --- Chỉ số độc nhất ---
        'rage_power': base_stats.get('rage_power', 1.0),
        'arcane_mastery': base_stats.get('arcane_mastery', 1.0),
        'shadow_affinity': base_stats.get('shadow_affinity', 1.0),
        'precision': base_stats.get('precision', 1.0),
        'divinity': base_stats.get('divinity', 1.0),
        'pact_strength': base_stats.get('pact_strength', 1.0),
        'curse_intensity': base_stats.get('curse_intensity', 1.0),
        'rune_attunement': base_stats.get('rune_attunement', 1.0),
        'equipment': {
            'weapon': None, # Vũ khí
            'chest': None,  # Giáp thân
            'head': None,   # Mũ
            'hands': None,  # Găng tay
            'legs': None,   # Quần/Giáp chân
            'feet': None,   # Giày
            'ring': None,   # Nhẫn
            'amulet': None, # Dây chuyền
        },
        'potions':3,
        'essence': 0, # Thêm tài nguyên mới: Tinh chất
        'gold': 50, # Thêm Vàng, cho một ít để khởi đầu
        'exp':0,
        'healing_power': base_stats.get('healing_power', 0),
        'summoning_power': base_stats.get('summoning_power', 0),
        'summons': [], # Sẽ được khởi tạo bên dưới
        'status': {}, # Thêm trường status để lưu các hiệu ứng
        'skill_cooldowns': {} # Thêm từ điển để theo dõi cooldown kỹ năng
    }

    # Cơ chế mới: Nếu là Triệu hồi sư, tạo 3 linh thú cố định ngay từ đầu
    if player_class == 'Triệu hồi sư':
        player_obj['summons'] = create_initial_summons()
    
    return player_obj

def ai_choose_evolution(player, evolutions: dict) -> str:
    """
    AI tự động chọn một hướng tiến hóa dựa trên các chỉ số hiện tại và vai trò của lớp nhân vật.
    """
    from player.classes import CLASS_ARCHETYPES, get_base_class
    from utils.display import slow_print # Import cục bộ để tránh phụ thuộc vòng tròn
    slow_print(f"\n{BRIGHT_CYAN}[AI] {player['name']} đang cân nhắc con đường tiến hóa của mình...{RESET}")
    
    best_choice = None
    highest_score = -1
    base_class = get_base_class(player['class'])

    # Xác định vai trò của lớp nhân vật
    archetype = "Unknown"
    for arch, classes in CLASS_ARCHETYPES.items():
        if base_class in classes:
            archetype = arch
            break

    for evo_name, evo_data in evolutions.items():
        score = 0

        # 1. Đánh giá chỉ số cộng thêm dựa trên trọng số của lớp (sử dụng lại CLASS_STAT_WEIGHTS)
        # Điều này giúp AI tự động ưu tiên các chỉ số quan trọng nhất cho lớp của mình.
        weights = CLASS_STAT_WEIGHTS.get(base_class, {})
        for stat, value in evo_data.items():
            if stat.startswith('bonus_'):
                actual_stat = stat.replace('bonus_', '')
                weight = weights.get(actual_stat, 0.5) # Trọng số mặc định là 0.5
                # Chuyển đổi giá trị % thành số để tính điểm
                stat_value = value * 100 if isinstance(value, float) and value < 1.0 else value
                score += stat_value * weight

        # 2. Đánh giá kỹ năng mới
        new_skill_name = evo_data.get('new_skill')
        if new_skill_name:
            from data.skills import SKILLS_DICT
            new_skill_data = SKILLS_DICT.get(new_skill_name, {})
            skill_type = new_skill_data.get('skill_type')

            # Thưởng điểm rất cao nếu kỹ năng mới lấp đầy một vai trò còn thiếu
            # Ví dụ: Một Cung Thủ chưa có kỹ năng AoE sẽ rất thích một hướng tiến hóa cho Mưa Tên.
            if skill_type == 'MultiTargetDamage' and not any(s.get('type') == 'MultiTargetDamage' for s in player['skills']):
                score += 100
            elif skill_type == 'Escape' and not any(s.get('type') == 'Escape' for s in player['skills']):
                score += 120 # Kỹ năng trốn thoát rất quý giá
            elif skill_type == 'Heal' and archetype == "Hỗ Trợ / Đa Dụng":
                score += 80
            else:
                score += 50 # Điểm thưởng cơ bản cho việc có kỹ năng mới

        # 3. Điểm thưởng dựa trên nhu cầu hiện tại (bù đắp điểm yếu) - Logic được giữ lại và tinh chỉnh
        is_squishy = player.get('defense', 0) < player.get('level', 1) * 3
        is_low_damage = player.get('base_attack', 0) < player.get('level', 1) * 3

        if is_squishy and (evo_data.get('bonus_defense', 0) > 0 or evo_data.get('bonus_hp', 0) > 0):
            score += 30 # Tăng điểm thưởng
        if is_low_damage and evo_data.get('bonus_attack', 0) > 0:
            score += 25 # Tăng điểm thưởng
        
        # 4. Thêm một chút ngẫu nhiên để tránh việc AI luôn chọn giống nhau
        score += random.uniform(0, 5)

        if score > highest_score:
            highest_score = score
            best_choice = evo_name

    if not best_choice:
        best_choice = random.choice(list(evolutions.keys()))

    slow_print(f"{BRIGHT_CYAN}[AI Quyết định] Sau khi cân nhắc, {player['name']} đã chọn con đường của một {best_choice}!{RESET}")
    return best_choice

def level_up(player):
    """Xử lý việc lên cấp cho người chơi, tăng chỉ số và hồi phục."""
    # Di chuyển logic xử lý lên cấp kỹ năng vào đây nếu cần
    messages = []
    # Ví dụ: for skill in player['skills']: skill['xp'] = 0
    
    player['level'] += 1

    if player['level'] == 10 and player['class'] in CLASS_EVOLUTIONS:
        base_class = player['class']
        evolutions = CLASS_EVOLUTIONS[base_class]
        messages.append(f"\n{BRIGHT_MAGENTA}*** {player['name']} đã đạt cấp 10! Thời khắc tiến hóa đã đến! ***{RESET}")
        
        # AI tự động chọn hướng tiến hóa
        chosen_evo_name = ai_choose_evolution(player, evolutions)
        chosen_evo_data = evolutions[chosen_evo_name]

        player['class'] = chosen_evo_name
        player['base_class'] = base_class # Lưu lại lớp gốc để dễ dàng tra cứu growth
        player['max_hp'] += chosen_evo_data.get('bonus_hp', 0)
        player['base_attack'] += chosen_evo_data.get('bonus_attack', 0)
        player['defense'] += chosen_evo_data.get('bonus_defense', 0)
        player['skills'].append({'name': chosen_evo_data['new_skill'], 'level': 1, 'xp': 0}) # Đảm bảo kỹ năng mới có cấu trúc đầy đủ
        messages.append(f"{BRIGHT_MAGENTA}Chúc mừng! {player['name']} đã tiến hóa thành {chosen_evo_name}!{RESET}")

    # Thông báo trước khi đạt cấp 10
    elif player['level'] == 9 and player['class'] in CLASS_EVOLUTIONS:
        messages.append(f"\n{BRIGHT_YELLOW}*** {player['name']} sắp đạt đến ngưỡng sức mạnh mới! Hãy chuẩn bị cho sự tiến hóa ở cấp 10. ***{RESET}")

    # Lưu lại chỉ số cũ để hiển thị mức tăng
    old_stats = {
        'max_hp': player['max_hp'],
        'base_attack': player['base_attack'],
        'defense': player['defense'],
        'healing_power': player.get('healing_power', 0),
        'summoning_power': player.get('summoning_power', 0)
    }
    
    # Tính toán lại toàn bộ chỉ số dựa trên cấp độ mới
    recalculate_stats(player)
    player['hp'] = player['max_hp'] # Hồi đầy máu khi lên cấp
    player['mana'] = player.get('max_mana', 0) # Hồi đầy mana khi lên cấp

    # Giao diện lên cấp mới
    title = f" LEVEL UP! {player['name']} đã đạt cấp {player['level']} "
    line = "═" * (len(title))
    messages.append(f"\n{BRIGHT_YELLOW}╔{line}╗")
    messages.append(f"║{title}║")
    messages.append(f"╚{line}╝{RESET}")
    messages.append(f"  {BRIGHT_CYAN}❤️  HP tối đa: +{int(player['max_hp'] - old_stats['max_hp'])} -> {int(player['max_hp'])}{RESET}")
    messages.append(f"  {BRIGHT_CYAN}⚔️  Attack: +{int(player['base_attack'] - old_stats['base_attack'])} -> {int(player['base_attack'])}{RESET}")
    messages.append(f"  {BRIGHT_CYAN}🛡️  Defense: +{int(player['defense'] - old_stats['defense'])} -> {int(player['defense'])}{RESET}")
    if player.get('healing_power', 0) > old_stats.get('healing_power', 0):
        messages.append(f"  {BRIGHT_CYAN}✨ Healing Power: +{int(player['healing_power'] - old_stats['healing_power'])} -> {int(player['healing_power'])}{RESET}")
    if player.get('summoning_power', 0) > old_stats.get('summoning_power', 0):
        messages.append(f"  {BRIGHT_CYAN}🌀 Summoning Power: +{int(player['summoning_power'] - old_stats['summoning_power'])} -> {int(player['summoning_power'])}{RESET}")
    
    return "\n".join(messages)

def recalculate_stats(player):
    """
    Tính toán lại toàn bộ chỉ số của người chơi dựa trên chỉ số gốc, cấp độ và trang bị.
    Hàm này đảm bảo tính nhất quán và tránh lỗi khi trang bị/tháo đồ.
    """
    current_class_name = player['class']
    base_class_name = player.get('base_class', get_base_class(player['class'])) # Lấy base_class nếu đã tiến hóa
    
    # Ưu tiên sử dụng growth của lớp đã tiến hóa nếu có, nếu không thì dùng của lớp gốc.
    base_class_data = PLAYER_CLASSES.get(base_class_name)
    if not base_class_data:
        # Fallback an toàn nếu không tìm thấy lớp gốc, mặc dù điều này không nên xảy ra.
        base_class_data = PLAYER_CLASSES[current_class_name]
    evolved_class_data = CLASS_EVOLUTIONS.get(base_class_name, {}).get(current_class_name)

    growth = base_class_data['growth'] # Mặc định là growth của lớp gốc
    if evolved_class_data and 'growth' in evolved_class_data:
        growth = evolved_class_data['growth'] # Ghi đè nếu lớp tiến hóa có growth riêng

    base_stats = base_class_data['base_stats']
    level = player['level']

    # Reset về chỉ số gốc theo cấp độ, bao gồm cả các chỉ số phụ
    player['max_hp'] = base_stats['hp'] + growth['hp'] * (level - 1)
    player['base_attack'] = base_stats['attack'] + growth['attack'] * (level - 1)
    player['attack'] = player['base_attack'] # Đảm bảo 'attack' được thiết lập rõ ràng
    player['max_mana'] = base_stats.get('mana', 0) + growth.get('mana', 0) * (level - 1)
    player['base_defense'] = base_stats['defense'] + growth['defense'] * (level - 1)
    player['crit'] = base_stats['crit'] + growth['crit'] * (level - 1)
    player['evasion'] = base_stats['evasion'] + growth['evasion'] * (level - 1)
    player['crit_damage'] = base_stats.get('crit_damage', 1.5) + growth.get('crit_damage', 0) * (level - 1)
    player['block_chance'] = base_stats.get('block_chance', 0) + growth.get('block_chance', 0) * (level - 1)
    player['magic_amplification'] = base_stats.get('magic_amplification', 1.0) + growth.get('magic_amplification', 0) * (level - 1)
    player['armor_penetration'] = base_stats.get('armor_penetration', 0) + growth.get('armor_penetration', 0) * (level - 1)
    player['debuff_potency'] = base_stats.get('debuff_potency', 1.0) + growth.get('debuff_potency', 0) * (level - 1)
    player['rune_charge_speed'] = base_stats.get('rune_charge_speed', 1.0) + growth.get('rune_charge_speed', 0) * (level - 1)
    player['healing_power'] = base_stats.get('healing_power', 0) + growth.get('healing_power', 0) * (level - 1)
    player['summoning_power'] = base_stats.get('summoning_power', 0) + growth.get('summoning_power', 0) * (level - 1)
    # --- Tăng trưởng chỉ số độc nhất ---
    player['rage_power'] = base_stats.get('rage_power', 1.0) + growth.get('rage_power', 0) * (level - 1)
    player['arcane_mastery'] = base_stats.get('arcane_mastery', 1.0) + growth.get('arcane_mastery', 0) * (level - 1)
    player['shadow_affinity'] = base_stats.get('shadow_affinity', 1.0) + growth.get('shadow_affinity', 0) * (level - 1)
    player['precision'] = base_stats.get('precision', 1.0) + growth.get('precision', 0) * (level - 1)
    player['divinity'] = base_stats.get('divinity', 1.0) + growth.get('divinity', 0) * (level - 1)
    player['pact_strength'] = base_stats.get('pact_strength', 1.0) + growth.get('pact_strength', 0) * (level - 1)
    player['curse_intensity'] = base_stats.get('curse_intensity', 1.0) + growth.get('curse_intensity', 0) * (level - 1)
    player['rune_attunement'] = base_stats.get('rune_attunement', 1.0) + growth.get('rune_attunement', 0) * (level - 1)
    player['mana_regen_bonus'] = 0 # Reset bonus hồi mana
    player['cooldown_reduction'] = 0 # Reset bonus giảm hồi chiêu

    # Cộng chỉ số từ tất cả các trang bị
    # Từ điển để theo dõi số lượng món đồ đã trang bị của mỗi bộ
    equipped_sets = {}
    for slot, item in player['equipment'].items():
        if item:
            # Cộng dồn chỉ số từ trang bị
            player['max_hp'] += item.get('hp', 0)
            player['max_mana'] += item.get('mana', 0)
            player['base_attack'] += item.get('attack', 0)
            player['base_defense'] += item.get('defense', 0)
            player['crit'] += item.get('crit', 0)
            player['evasion'] += item.get('evasion', 0)
            player['crit_damage'] += item.get('crit_damage', 0)
            player['block_chance'] += item.get('block_chance', 0)
            player['magic_amplification'] += item.get('magic_amplification', 0)
            player['armor_penetration'] += item.get('armor_penetration', 0)
            player['debuff_potency'] += item.get('debuff_potency', 0)
            player['rune_charge_speed'] += item.get('rune_charge_speed', 0)
            player['healing_power'] += item.get('healing_power', 0)
            player['summoning_power'] += item.get('summoning_power', 0)
            player['mana_regen_bonus'] += item.get('mana_regen_bonus', 0)
            player['cooldown_reduction'] += item.get('cooldown_reduction', 0)
            # Đếm số món trong bộ
            set_name = item.get('set')
            if set_name:
                equipped_sets[set_name] = equipped_sets.get(set_name, 0) + 1

    # --- Kích hoạt hiệu ứng bộ (Data-Driven) ---
    from player.sets import SET_BONUSES # Import cấu trúc dữ liệu mới
    # Reset các hiệu ứng đặc biệt từ bộ trang bị trước khi tính toán lại
    player['set_effects'] = {}

    for set_name, count in equipped_sets.items():
        if set_name in SET_BONUSES:
            set_data = SET_BONUSES[set_name]
            for required_count, bonus_info in sorted(set_data.items()):
                if count >= required_count:
                    # Lưu lại các hiệu ứng đặc biệt để xử lý trong combat
                    if 'special_effect' in bonus_info:
                        if set_name not in player['set_effects']:
                            player['set_effects'][set_name] = {}
                        player['set_effects'][set_name][required_count] = bonus_info['special_effect']

                    # Cộng chỉ số trực tiếp
                    for stat, value in bonus_info['stats'].items():
                        # Xử lý cộng dồn cho các chỉ số
                        player[stat] = player.get(stat, 0) + value

    # Đảm bảo máu hiện tại không vượt quá máu tối đa mới
    player['hp'] = min(player['hp'], player['max_hp'])
    player['mana'] = min(player.get('mana', 0), player['max_mana'])

def random_player():
    chosen_class = random.choice(list(PLAYER_CLASSES.keys()))
    # Giờ đây create_player đã xử lý việc tạo skill object
    return create_player(chosen_class, random.choice(['Người Hồn','Kẻ Lạc','Bóng Tối','Thế Giới Cũ']))

# --- LOGIC TÍNH ĐIỂM VẬT PHẨM (ĐƯỢC DI CHUYỂN TỪ ITEM_UTILS.PY) ---

CLASS_STAT_WEIGHTS = {
    'Chiến binh': {'attack': 0.7, 'defense': 1.3, 'hp': 0.8, 'block_chance': 1.2, 'crit': 0.2, 'evasion': 0.1},
    'Pháp sư': {'attack': 1.0, 'defense': 0.2, 'hp': 0.3, 'magic_amplification': 1.5, 'crit': 0.8, 'evasion': 0.5},
    'Sát thủ': {'attack': 1.0, 'defense': 0.3, 'hp': 0.4, 'crit': 1.2, 'crit_damage': 1.2, 'evasion': 1.0},
    'Cung Thủ': {'attack': 1.0, 'defense': 0.3, 'hp': 0.4, 'crit': 0.8, 'armor_penetration': 1.2, 'evasion': 0.6},
    'Mục sư': {'attack': 0.5, 'defense': 0.6, 'hp': 0.7, 'healing_power': 1.6, 'crit': 0.1, 'evasion': 0.2},
    'Triệu hồi sư': {'attack': 0.4, 'defense': 0.6, 'hp': 0.7, 'summoning_power': 1.7, 'crit': 0.1, 'evasion': 0.2},
    'Nhà Nguyền Rủa': {'attack': 0.5, 'defense': 0.4, 'hp': 0.5, 'debuff_potency': 1.6, 'crit': 0.3, 'evasion': 0.3},
    'Chiến Binh Cổ Ngữ': {'attack': 0.8, 'defense': 0.7, 'hp': 0.6, 'rune_charge_speed': 1.2, 'crit': 0.5, 'evasion': 0.4},
}

# Tên kỹ năng (tập trung để dễ bảo trì)
SKILL_SUMMON_BEAST = 'Triệu Hồi Linh Thú'

def calculate_item_score(player: dict, item: dict | None) -> float:
    """Tính toán điểm giá trị cho một vật phẩm dựa trên lớp và trạng thái hiện tại của người chơi."""
    if not item:
        return 0.0
    
    from player.sets import SET_BONUSES
    base_class = get_base_class(player['class'])
    weights = CLASS_STAT_WEIGHTS.get(base_class, {})
    score = 0.0

    # 1. Điểm dựa trên chỉ số thô và trọng số của lớp
    raw_stats = {
        'attack': item.get('attack', 0), 'defense': item.get('defense', 0), 'hp': item.get('hp', 0),
        'crit': item.get('crit', 0) * 100, 'evasion': item.get('evasion', 0) * 100,
        'magic_amplification': item.get('magic_amplification', 0) * 100,
        'armor_penetration': item.get('armor_penetration', 0) * 100,
        'healing_power': item.get('healing_power', 0), 'summoning_power': item.get('summoning_power', 0),
        'debuff_potency': item.get('debuff_potency', 0) * 100, 'block_chance': item.get('block_chance', 0) * 100,
        'crit_damage': item.get('crit_damage', 0) * 100, 'rune_charge_speed': item.get('rune_charge_speed', 0) * 100,
    }
    for stat, value in raw_stats.items():
        if weights.get(stat, 0) > 0:
            score += value * weights[stat]

    # 2. Thưởng tương tác (ví dụ: crit + crit_damage)
    if item.get('crit', 0) > 0 and item.get('crit_damage', 0) > 0:
        score += (item['crit'] * 100) * (item['crit_damage'] * 100) * 0.5

    # 3. Điều chỉnh dựa trên nhu cầu (ví dụ: ưu tiên phòng thủ nếu "máu giấy")
    is_squishy = player.get('defense', 0) < player.get('level', 1) * 2
    is_defensive_item = any(item.get(stat, 0) > 0 for stat in ['defense', 'hp', 'block_chance'])
    if is_squishy and is_defensive_item:
        score *= 1.2

    # 4. Điều chỉnh dựa trên kỹ năng (ví dụ: giảm giá trị sức mạnh triệu hồi nếu không có kỹ năng triệu hồi)
    known_skills = {s['name'] for s in player.get('skills', [])}
    if SKILL_SUMMON_BEAST not in known_skills and item.get('summoning_power', 0) > 0:
        score *= 0.1

    # 5. Thưởng cho vật phẩm hoàn thành bộ (LOGIC TỐI ƯU)
    if 'set' in item:
        set_name = item['set']
        set_bonuses_data = SET_BONUSES.get(set_name, {})

        # Đếm số món đồ trong bộ đang được trang bị (không tính món đang được thay thế nếu cùng bộ)
        current_item_in_slot = player.get('equipment', {}).get(item.get('slot'))
        current_set_pieces = sum(1 for equipped_item in player.get('equipment', {}).values()
                                  if equipped_item and equipped_item.get('set') == set_name and equipped_item != current_item_in_slot)
        potential_set_pieces = current_set_pieces + 1

        # Tính điểm thưởng từ các mốc của bộ
        set_bonus_score = 0
        for num_pieces, bonuses in set_bonuses_data.items():
            # Nếu trang bị món này sẽ KÍCH HOẠT được mốc thưởng
            if potential_set_pieces == num_pieces:
                # Tính điểm của các chỉ số thưởng như một vật phẩm ảo
                bonus_item = bonuses.copy()
                bonus_item_score = calculate_item_score(player, bonus_item)
                set_bonus_score += bonus_item_score * 1.5 # Thưởng thêm 50% vì đã kích hoạt được mốc

        score += set_bonus_score

    # 5. Thưởng độ hiếm và Huyền thoại
    rarity_bonus = {'common': 1.0, 'uncommon': 1.2, 'rare': 1.5, 'epic': 2.0, 'legendary': 3.0}.get(item.get('rarity'), 1.0)
    score *= rarity_bonus
    if item.get('legendary_effect'):
        score += 500  # Vật phẩm huyền thoại gần như luôn là một nâng cấp

    return score
