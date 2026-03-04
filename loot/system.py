# d:\testSomething\loot\system.py
import random
import pickle # Thêm thư viện pickle
from data.skills import SKILLS_DICT

# --- Dữ liệu vật phẩm ---
WEAPONS = {
    'common': [
        {'name': 'Dao Găm Rỉ Sét', 'attack': 3, 'crit': 0.02},
        {'name': 'Trượng Gỗ Thánh Hóa', 'attack': 2, 'healing_power': 5, 'class_specific': 'Mục sư'},
        {'name': 'Kiếm Ngắn Cũ', 'attack': 4},
    ],
    'uncommon': [
        {'name': 'Kiếm Sắt', 'attack': 8, 'defense': 1},
        {'name': 'Trượng Phép Tập Sự', 'attack': 5, 'magic_amplification': 1.12},
        {'name': 'Cung Săn', 'attack': 7, 'armor_penetration': 0.05, 'class_specific': 'Cung Thủ'},
        {'name': 'Chùy Gai', 'attack': 6, 'defense': 3, 'class_specific': 'Chiến binh'},
        {'name': 'Dao Găm Móc', 'attack': 7, 'crit': 0.08, 'class_specific': 'Sát thủ'}, # MỚI
        {'name': 'Lưỡi Hái Bệnh Dịch', 'attack': 6, 'debuff_potency': 1.05, 'class_specific': 'Nhà Nguyền Rủa'},
    ],
    'rare': [
        {'name': 'Đại Kiếm Thép', 'attack': 15, 'hp': 20},
        {'name': 'Quyền Trượng Cổ Ngữ', 'attack': 10, 'magic_amplification': 1.20, 'rune_charge_speed': 1.1, 'class_specific': 'Chiến Binh Cổ Ngữ'}, # MỚI
        {'name': 'Nỏ Tinh Xảo', 'attack': 12, 'armor_penetration': 0.15},
        {'name': 'Búa Phán Quyết', 'attack': 11, 'healing_power': 15, 'class_specific': 'Mục sư'},
        {'name': 'Vật Tổ Triệu Hồn', 'attack': 8, 'summoning_power': 20, 'class_specific': 'Triệu hồi sư'},
        {'name': 'Cặp Nanh Độc', 'attack': 13, 'crit': 0.12, 'crit_damage': 1.6, 'class_specific': 'Sát thủ'}, # MỚI
        {'name': 'Nhẫn Giao Ước Linh Hồn', 'slot': 'ring', 'summoning_power': 15, 'hp': 10, 'class_specific': 'Triệu hồi sư'},
        {'name': 'Cung Tên Tẩm Độc', 'attack': 11, 'crit': 0.08, 'debuff_potency': 1.1, 'class_specific': 'Cung Thủ'}, # MỚI
        # Bắt đầu Bộ "Cuồng Phong"
        {'name': 'Mũ Cuồng Phong', 'slot': 'head', 'attack': 3, 'crit': 0.03, 'set': 'Cuồng Phong'},
        {'name': 'Áo Cuồng Phong', 'slot': 'chest', 'attack': 7, 'evasion': 0.05, 'set': 'Cuồng Phong'},
        # Bắt đầu Bộ "Hộ Vệ Thép"
        {'name': 'Giáp Chân Sắt Hộ Vệ', 'slot': 'legs', 'defense': 10, 'hp': 25, 'set': 'Hộ Vệ Thép'}, # MỚI
        {'name': 'Giày Sắt Hộ Vệ', 'slot': 'feet', 'defense': 5, 'hp': 15, 'set': 'Hộ Vệ Thép'}, # MỚI
        {'name': 'Nhẫn Sắt Hộ Vệ', 'slot': 'ring', 'defense': 3, 'hp': 10, 'set': 'Hộ Vệ Thép'}, # MỚI
        {'name': 'Mũ Sắt Hộ Vệ', 'slot': 'head', 'defense': 8, 'hp': 20, 'set': 'Hộ Vệ Thép'},
        {'name': 'Giáp Thép Hộ Vệ', 'slot': 'chest', 'defense': 15, 'block_chance': 0.03, 'set': 'Hộ Vệ Thép'},
    ],
    'epic': [
        {'name': 'Song Đao Bóng Tối', 'attack': 20, 'crit': 0.1, 'crit_damage': 1.7, 'class_specific': 'Sát thủ'}, # MỚI
        {'name': 'Pháp Điển Nguyên Tố', 'attack': 15, 'magic_amplification': 1.35, 'elemental_damage': 10},
        {'name': 'Cung Dài Hắc Ám', 'attack': 22, 'lifesteal': 0.05},
        {'name': 'Khiên Tường Thép', 'attack': 18, 'defense': 15, 'block_chance': 0.1, 'class_specific': 'Chiến binh'},
        {'name': 'Nhẫn Cuồng Phong', 'slot': 'ring', 'attack': 4, 'crit_damage': 1.3, 'set': 'Cuồng Phong'},
        {'name': 'Sách Nguyền Hắc Ám', 'attack': 14, 'debuff_potency': 1.25, 'class_specific': 'Nhà Nguyền Rủa'},
        # Tiếp tục Bộ "Cuồng Phong"
        {'name': 'Giày Cuồng Phong', 'slot': 'feet', 'attack': 5, 'evasion': 0.07, 'set': 'Cuồng Phong'},
        {'name': 'Quần Cuồng Phong', 'slot': 'legs', 'attack': 6, 'crit': 0.04, 'set': 'Cuồng Phong'}, # MỚI
        # Tiếp tục Bộ "Hộ Vệ Thép"
        {'name': 'Quần Thép Hộ Vệ', 'slot': 'legs', 'defense': 18, 'block_chance': 0.05, 'set': 'Hộ Vệ Thép'}, # MỚI
        {'name': 'Trượng Hư Không', 'attack': 18, 'magic_amplification': 1.4, 'evasion': 0.1, 'class_specific': 'Pháp sư'}, # MỚI
    ],
    'legendary': [
        {'name': 'Thần Kiếm Muramasa', 'attack': 35, 'lifesteal': 0.1, 'legendary_effect': 'muramasa_curse'},
        {'name': 'Quyền Trượng Bão Tố', 'attack': 25, 'magic_amplification': 1.5, 'legendary_effect': 'stormheart'},
        {'name': 'Cung Thần Gió', 'attack': 30, 'evasion': 0.15, 'legendary_effect': 'wind_spirit'},
        {'name': 'Trái Tim Của Núi', 'attack': 25, 'defense': 25, 'hp': 100, 'legendary_effect': 'mountain_heart', 'class_specific': 'Chiến binh'},
        {'name': 'Di Vật Thánh Thần', 'attack': 20, 'healing_power': 40, 'legendary_effect': 'divine_relic', 'class_specific': 'Mục sư'},
        {'name': 'Lưỡi Hái Đoạt Mệnh', 'attack': 30, 'crit': 0.15, 'crit_damage': 2.0, 'legendary_effect': 'reaping_strike', 'class_specific': 'Sát thủ'}, # MỚI
        {'name': 'Nỏ Thần Xuyên Phá', 'attack': 32, 'armor_penetration': 0.5, 'legendary_effect': 'sundering_bolts', 'class_specific': 'Cung Thủ'}, # MỚI
    ]
}

ARMORS = {
    'common': [
        {'name': 'Áo Vải Rách', 'defense': 2, 'hp': 5},
        {'name': 'Giáp Da Mòn', 'defense': 3},
    ],
    'uncommon': [
        {'name': 'Giáp Sắt Nhẹ', 'defense': 6, 'hp': 15},
        {'name': 'Áo Choàng Pháp Sư', 'defense': 3, 'magic_amplification': 1.05, 'class_specific': 'Pháp sư'},
        {'name': 'Quần Vải Thường', 'slot': 'legs', 'defense': 3, 'hp': 10},
        {'name': 'Quần Da Thường', 'slot': 'legs', 'defense': 4, 'evasion': 0.02}, # MỚI
    ],
    'rare': [
        {'name': 'Giáp Thép Chiến Binh', 'defense': 12, 'block_chance': 0.05},
        {'name': 'Áo Choàng Hư Ảnh', 'defense': 7, 'evasion': 0.08, 'crit_damage': 1.1, 'class_specific': 'Sát thủ'},
        {'name': 'Giáp Cổ Ngữ Sấm Sét', 'slot': 'chest', 'defense': 10, 'rune_charge_speed': 1.15, 'set': 'Cổ Ngữ Sấm Sét', 'class_specific': 'Chiến Binh Cổ Ngữ'}, # MỚI
    ],
    'epic': [
        {'name': 'Giáp Hộ Vệ Cổ Đại', 'defense': 20, 'hp': 50, 'status_resist': 0.1},
        {'name': 'Áo Choàng Tinh Tú', 'defense': 12, 'magic_amplification': 1.15, 'evasion': 0.05},
        {'name': 'Áo Choàng Bóng Đêm', 'slot': 'chest', 'defense': 10, 'evasion': 0.15, 'crit': 0.05, 'set': 'Bóng Đêm', 'class_specific': 'Sát thủ'},
        # Bắt đầu Bộ "Bóng Đêm"
        {'name': 'Quần Bóng Đêm', 'slot': 'legs', 'evasion': 0.08, 'crit': 0.05, 'set': 'Bóng Đêm', 'class_specific': 'Sát thủ'}, # MỚI
        {'name': 'Giày Bóng Đêm', 'slot': 'feet', 'evasion': 0.1, 'crit': 0.03, 'set': 'Bóng Đêm', 'class_specific': 'Sát thủ'}, # MỚI
        {'name': 'Nhẫn Bóng Đêm', 'slot': 'ring', 'crit': 0.05, 'crit_damage': 1.1, 'set': 'Bóng Đêm', 'class_specific': 'Sát thủ'}, # MỚI
        {'name': 'Găng Tay Thép Hộ Vệ', 'slot': 'hands', 'defense': 7, 'hp': 15, 'set': 'Hộ Vệ Thép'},
    ],
    'legendary': [
        {'name': 'Giáp Bất Diệt', 'defense': 30, 'hp': 100, 'legendary_effect': 'undying_will'},
        {'name': 'Lá Chắn Thánh Quang', 'defense': 25, 'healing_power': 20, 'legendary_effect': 'holy_bulwark'},
        {'name': 'Quần Giáp Thiên Thần', 'slot': 'legs', 'defense': 20, 'hp': 50, 'legendary_effect': 'divine_grace'}, # MỚI
        # Thêm các vật phẩm cho bộ "Linh Thú"
        {'name': 'Vòng Tay Triệu Hồn', 'slot': 'hands', 'summoning_power': 20, 'hp': 30, 'set': 'Linh Thú', 'class_specific': 'Triệu hồi sư'},
        {'name': 'Dây Chuyền Tinh Linh', 'slot': 'amulet', 'summoning_power': 25, 'evasion': 0.05, 'set': 'Linh Thú', 'class_specific': 'Triệu hồi sư'},
        # Thêm các vật phẩm cho bộ "Hắc Ám"
        {'name': 'Mặt Nạ Hắc Ám', 'slot': 'head', 'attack': 15, 'debuff_potency': 1.1, 'set': 'Hắc Ám', 'class_specific': 'Nhà Nguyền Rủa'},
        {'name': 'Quần Hắc Ám', 'slot': 'legs', 'defense': 12, 'debuff_potency': 1.05, 'set': 'Hắc Ám', 'class_specific': 'Nhà Nguyền Rủa'},
        # Thêm các vật phẩm cho bộ "Cổ Ngữ"
        {'name': 'Găng Tay Cổ Ngữ', 'slot': 'hands', 'attack': 10, 'rune_charge_speed': 1.15, 'set': 'Cổ Ngữ', 'class_specific': 'Chiến Binh Cổ Ngữ'},
        {'name': 'Giày Hermes', 'slot': 'feet', 'defense': 10, 'evasion': 0.2, 'legendary_effect': 'godspeed'}, # MỚI
    ]
}

ACCESSORIES = { # Có thể tạo một từ điển riêng cho phụ kiện nếu muốn
    'common': [
        {'name': 'Nhẫn Sắt', 'slot': 'ring', 'attack': 1},
        {'name': 'Dây Chuyền Gỗ', 'slot': 'amulet', 'hp': 5},
    ],
    'uncommon': [
        {'name': 'Nhẫn Bạc', 'slot': 'ring', 'attack': 2, 'crit': 0.01},
        {'name': 'Dây Chuyền Đồng', 'slot': 'amulet', 'hp': 10, 'defense': 2},
    ],
    'rare': [
        {'name': 'Nhẫn Vàng', 'slot': 'ring', 'attack': 3, 'crit': 0.02, 'crit_damage': 1.1},
        {'name': 'Dây Chuyền Đá Quý', 'slot': 'amulet', 'hp': 20, 'magic_amplification': 1.05},
    ],
    'epic': [
        {'name': 'Nhẫn Cổ Ngữ', 'slot': 'ring', 'attack': 5, 'rune_charge_speed': 1.1, 'class_specific': 'Chiến Binh Cổ Ngữ'},
        {'name': 'Dây Chuyền Cổ Ngữ Sấm Sét', 'slot': 'amulet', 'attack': 4, 'rune_charge_speed': 1.1, 'set': 'Cổ Ngữ Sấm Sét', 'class_specific': 'Chiến Binh Cổ Ngữ'}, # MỚI
        {'name': 'Nhẫn Cổ Ngữ Sấm Sét', 'slot': 'ring', 'attack': 3, 'rune_charge_speed': 1.2, 'set': 'Cổ Ngữ Sấm Sét', 'class_specific': 'Chiến Binh Cổ Ngữ'}, # MỚI
        {'name': 'Dây Chuyền Linh Hồn', 'slot': 'amulet', 'summoning_power': 15, 'hp': 30, 'class_specific': 'Triệu hồi sư'},
    ],
    'legendary': [
        {'name': 'Nhẫn Vĩnh Cửu', 'slot': 'ring', 'attack': 10, 'defense': 10, 'hp': 50, 'legendary_effect': 'eternal_life'},
        {'name': 'Dây Chuyền Định Mệnh', 'slot': 'amulet', 'crit': 0.1, 'evasion': 0.1, 'legendary_effect': 'fate_weaver'},
    ]
}

CONSUMABLES = [
    # Vật phẩm hồi máu giờ là một consumable với effect riêng
    {'name': 'Bình Máu Nhỏ', 'type': 'consumable', 'effect': 'use_heal_potion', 'heal_percent': 0.3, 'rarity': 'common'},
    {'name': 'Bình Mana Nhỏ', 'type': 'consumable', 'effect': 'use_mana_potion', 'mana_percent': 0.3, 'rarity': 'common'},
    {'name': 'Thuốc Giải', 'type': 'consumable', 'effect': 'cleanse_dots', 'rarity': 'common'},
    {'name': 'Bùa Tấn Công', 'type': 'consumable', 'effect': 'increase_attack', 'duration': 3, 'rarity': 'uncommon'},
    {'name': 'Bùa Phòng Thủ', 'type': 'consumable', 'effect': 'increase_defense', 'duration': 3, 'rarity': 'uncommon'},
    # Vật phẩm mới
    {'name': 'Lựu Đạn Choáng', 'type': 'consumable', 'effect': 'stun_enemy', 'rarity': 'uncommon'},
    {'name': 'Bom Khói', 'type': 'consumable', 'effect': 'blind_enemy', 'rarity': 'uncommon'},
    {'name': 'Bùa Né Tránh', 'type': 'consumable', 'effect': 'evasion_boost', 'duration': 2, 'rarity': 'rare'},
    {'name': 'Tinh Chất Kinh Nghiệm', 'type': 'consumable', 'effect': 'exp_boost', 'duration': 5, 'value': 0.2, 'rarity': 'rare'}, # Tăng 20% EXP
]
SHOP_ITEMS = ['Bình Máu Nhỏ', 'Bình Mana Nhỏ', 'Thuốc Giải'] # Chỉ định rõ các vật phẩm bán trong shop

# Lọc các kỹ năng có thể học được từ SKILLS_DICT
SKILL_BOOKS = [skill for skill in SKILLS_DICT.values() if skill.get('learnable')]

RARITY_WEIGHTS = {
    'common': 60,
    'uncommon': 25,
    'rare': 10,
    'epic': 4,
    'legendary': 1,
}

def _generate_relic_lore(hero: dict) -> str:
    """Tạo một đoạn lore ngắn cho di vật của một huyền thoại."""
    feats = []
    if hero.get('level', 1) > 20:
        feats.append(f"người đã đạt đến đỉnh cao sức mạnh ở cấp {hero['level']}")
    if hero.get('monsters_defeated', 0) > 50:
        feats.append(f"kẻ đã hạ gục hơn {hero['monsters_defeated']} quái vật")

    hero_class = hero.get('class', 'Chiến binh')
    if 'Chiến binh' in hero_class:
        feats.append("một hộ vệ không thể lay chuyển")
    elif 'Pháp sư' in hero_class:
        feats.append("một pháp sư với quyền năng vô hạn")
    elif 'Sát thủ' in hero_class:
        feats.append("một bóng ma lướt đi trong đêm")

    if not feats:
        return f"Từng thuộc về {hero.get('name', 'một anh hùng vô danh')}, người đã chiến đấu kiên cường trong đấu trường."

    chosen_feat = random.choice(feats)
    return f"Từng thuộc về {hero.get('name', 'anh hùng vô danh')}, {chosen_feat}."

def _choose_rarity(min_rarity='common'):
    """Chọn một độ hiếm dựa trên trọng số, có xét đến độ hiếm tối thiểu."""
    rarities = list(RARITY_WEIGHTS.keys())
    weights = list(RARITY_WEIGHTS.values())

    # Lọc ra các độ hiếm hợp lệ
    try:
        min_index = rarities.index(min_rarity)
    except ValueError:
        min_index = 0 # Mặc định là common nếu không tìm thấy

    valid_rarities = rarities[min_index:]
    valid_weights = weights[min_index:]

    return random.choices(valid_rarities, weights=valid_weights, k=1)[0]

def get_random_loot(player, min_rarity='common'):
    """
    Hàm chính để tạo vật phẩm rơi ra.
    Hệ thống được thiết kế lại để rõ ràng, cân bằng và không có lỗi logic.
    Luôn đảm bảo trả về một vật phẩm.
    """
    # --- Cơ chế Di Sản Huyền Thoại ---
    # Có một tỷ lệ rất nhỏ (ví dụ: 0.5%) để một vật phẩm của huyền thoại xuất hiện
    if random.random() < 0.005:
        try:
            with open("legends.pkl", 'rb') as f:
                legends = pickle.load(f)
            if legends:
                hero = random.choice(legends)
                hero_equipment = [item for item in hero.get('equipment', {}).values() if item]
                if hero_equipment:
                    lost_relic = random.choice(hero_equipment).copy()
                    lost_relic['name'] = f"Di vật của {hero['name']}: {lost_relic['name']}"
                    # Thêm Lore Snippet vào mô tả
                    lore_snippet = _generate_relic_lore(hero)
                    original_desc = lost_relic.get('description', '')
                    lost_relic['description'] = f"{original_desc} ({lore_snippet})" if original_desc else lore_snippet

                    lost_relic['rarity'] = 'legendary' # Di vật luôn là huyền thoại
                    return lost_relic
        except (FileNotFoundError, EOFError):
            pass # Bỏ qua nếu chưa có huyền thoại nào

    # --- Logic loot thông thường ---
    rarity = _choose_rarity(min_rarity)
    player_class = player.get('class')

    # Thử tạo các loại vật phẩm theo thứ tự ưu tiên, nếu loại trước không tạo được thì thử loại tiếp theo.
    # 1. Thử tạo trang bị (60% cơ hội)
    if random.random() < 0.70:
        item = _generate_equipment(player, rarity)
        if item:
            return item

    # 2. Nếu không tạo được trang bị, thử tạo sách kỹ năng (15% cơ hội)
    if random.random() < 0.50: # Tỷ lệ này là 50% của 30% còn lại
        item = _generate_skillbook(player, rarity)
        if item:
            return item

    # 3. Nếu vẫn không được, tạo vật phẩm tiêu thụ
    item = _generate_consumable(rarity)
    if item:
        return item

    # 4. Fallback cuối cùng: Nếu tất cả đều thất bại, tạo một món đồ trang bị 'common' bất kỳ.
    # Điều này đảm bảo hàm không bao giờ trả về None.
    return _generate_equipment(player, 'common')

def _generate_equipment(player, rarity, player_level=1):
    """Tạo một món trang bị ngẫu nhiên, có ưu tiên cho lớp nhân vật."""
    player_class = player.get('class')
    # 1. Chọn loại vật phẩm (vũ khí, giáp, phụ kiện)
    item_category = random.choices(
        ['weapon', 'armor', 'accessory'],
        weights=[40, 40, 20], k=1
    )[0]
    
    # 2. Xác định pool vật phẩm nguồn dựa trên slot_type
    item_pool_source = {'weapon': WEAPONS, 'armor': ARMORS, 'accessory': ACCESSORIES}[item_category]
    
    # 3. Lấy danh sách các vật phẩm ở độ hiếm đã chọn, nếu không có thì lấy từ độ hiếm thấp hơn
    rarities_ordered = list(RARITY_WEIGHTS.keys())
    current_rarity_index = rarities_ordered.index(rarity)
    
    potential_items = []
    while not potential_items and current_rarity_index >= 0:
        current_rarity = rarities_ordered[current_rarity_index]
        potential_items = item_pool_source.get(current_rarity, [])
        current_rarity_index -= 1
    
    if not potential_items:
        # Fallback an toàn hơn: Nếu không tìm thấy, trả về một vũ khí common bất kỳ.
        fallback_item = random.choice(WEAPONS['common']).copy()
        fallback_item.update({'type': 'weapon', 'rarity': 'common', 'slot': 'weapon'})
        return fallback_item
    
    # --- Logic Loot Thông minh theo Lớp ---
    class_specific_pool = [item for item in potential_items if item.get('class_specific') == player_class]
    generic_pool = [item for item in potential_items if not item.get('class_specific')] # Đồ chung
    
    # 70% cơ hội nhận đồ chuyên dụng, 30% nhận đồ chung
    chosen_item = None
    if class_specific_pool and random.random() < 0.7:
        chosen_item = random.choice(class_specific_pool).copy() # Chọn từ đồ chuyên dụng
    elif generic_pool:
        chosen_item = random.choice(generic_pool).copy() # Chọn từ đồ chung
    elif class_specific_pool: # Fallback: Nếu không có đồ chung nhưng có đồ chuyên dụng (và random < 0.7 không xảy ra)
        chosen_item = random.choice(class_specific_pool).copy()
    else: # Fallback cuối cùng: Chọn bất kỳ từ pool (chỉ xảy ra nếu không có đồ chuyên dụng hay chung)
        chosen_item = random.choice(potential_items).copy()
    
    # Thêm các thuộc tính chung
    chosen_item['type'] = item_category
    chosen_item['rarity'] = rarity
    # Gán slot mặc định nếu không có
    if 'slot' not in chosen_item:
        if item_category == 'weapon': chosen_item['slot'] = 'weapon'
        elif item_category == 'armor': chosen_item['slot'] = 'chest'
        elif item_category == 'accessory': chosen_item['slot'] = 'ring'
    return chosen_item
def _generate_consumable(rarity='common', player_level=1):
    """Tạo một vật phẩm tiêu thụ ngẫu nhiên."""
    rarities_ordered = list(RARITY_WEIGHTS.keys())
    try:
        current_rarity_index = rarities_ordered.index(rarity)
    except ValueError:
        current_rarity_index = 0
    possible_consumables = []
    while not possible_consumables and current_rarity_index >= 0:
        current_rarity = rarities_ordered[current_rarity_index]
        possible_consumables = [c for c in CONSUMABLES if c['rarity'] == current_rarity]
        current_rarity_index -= 1
    return random.choice(possible_consumables).copy() if possible_consumables else None
# Giả định logic trong file d:\testSomething\loot\system.py

def _generate_skillbook(player, rarity='rare'):
    """
    Tạo ra một sách kỹ năng ngẫu nhiên mà người chơi chưa học
    và phù hợp với lớp nhân vật của họ.
    """
    from data.skills import SKILLS
    from player.classes import get_base_class
    from data.skills import SKILLS_DICT


    player_class = get_base_class(player['class'])
    known_skills = {s['name'] for s in player.get('skills', [])}

    # Lọc ra các kỹ năng có thể học được
    learnable_skills = [
        skill for skill in SKILLS
        if skill.get('learnable') and
           skill['name'] not in known_skills and 
           not skill.get('is_core_skill') and 
           skill.get('type') != 'passive' and # Loại bỏ kỹ năng bị động
           not skill.get('is_bloodline_skill') and # Loại bỏ kỹ năng huyết thống
           (not skill.get('required_class') or player_class in skill.get('required_class'))
    ]

    if not learnable_skills:
        return None

    chosen_skill = random.choice(learnable_skills)
    
    return {
        'name': f"Cổ thư: {chosen_skill['name']}",
        'type': 'skillbook',
        'rarity': rarity,
        'skill_name': chosen_skill['name'],
        'desc': f"Một cuốn sách cổ chứa đựng kiến thức về kỹ năng '{chosen_skill['name']}'."
    }
