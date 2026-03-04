"""
Module này chứa các hàm tiện ích liên quan đến vật phẩm,
bao gồm cả logic tính điểm vật phẩm cho AI.
Việc tách ra khỏi ai.py giúp tránh phụ thuộc vòng tròn.
"""
from typing import Dict, Any, Optional

# --- Đánh Giá Vật Phẩm cho AI ---

CLASS_STAT_WEIGHTS = {
    'Chiến binh': {'attack': 0.7, 'defense': 1.3, 'hp': 0.8, 'block_chance': 1.2, 'crit': 0.2, 'evasion': 0.1, 'mana': 0.1},
    'Pháp sư': {'attack': 1.0, 'defense': 0.2, 'hp': 0.3, 'magic_amplification': 1.5, 'crit': 0.8, 'evasion': 0.5, 'mana': 1.2},
    'Sát thủ': {'attack': 1.0, 'defense': 0.3, 'hp': 0.4, 'crit': 1.2, 'crit_damage': 1.2, 'evasion': 1.0, 'mana': 0.4},
    'Cung Thủ': {'attack': 1.0, 'defense': 0.3, 'hp': 0.4, 'crit': 1.1, 'crit_damage': 1.0, 'armor_penetration': 1.2, 'evasion': 0.6, 'mana': 0.5},
    'Mục sư': {'attack': 0.5, 'defense': 0.6, 'hp': 0.7, 'healing_power': 1.6, 'crit': 0.1, 'evasion': 0.2, 'mana': 1.0},
    'Triệu hồi sư': {'attack': 0.4, 'defense': 0.6, 'hp': 0.7, 'summoning_power': 1.7, 'crit': 0.1, 'evasion': 0.2, 'mana': 1.1},
    'Nhà Nguyền Rủa': {'attack': 0.5, 'defense': 0.4, 'hp': 0.5, 'debuff_potency': 1.6, 'crit': 0.3, 'evasion': 0.3, 'mana': 0.9},
    'Chiến Binh Cổ Ngữ': {'attack': 0.8, 'defense': 0.7, 'hp': 0.6, 'rune_charge_speed': 1.2, 'crit': 0.5, 'evasion': 0.4, 'mana': 0.3},
}

# Tên kỹ năng (tập trung để dễ bảo trì)
SKILL_SUMMON_BEAST = 'Triệu Hồi Linh Thú'

def calculate_item_score(player: Dict[str, Any], item: Optional[Dict[str, Any]]) -> float:
    """Tính toán điểm giá trị cho một vật phẩm dựa trên lớp và trạng thái hiện tại của người chơi."""
    if not item:
        return 0.0
    
    from player.sets import SET_BONUSES
    from player.classes import get_base_class
    base_class = get_base_class(player['class'])
    weights = CLASS_STAT_WEIGHTS.get(base_class, {})
    score = 0.0

    # 1. Điểm dựa trên chỉ số thô và trọng số của lớp
    raw_stats = {
        'attack': item.get('attack', 0), 'defense': item.get('defense', 0), 'hp': item.get('hp', 0), 'mana': item.get('mana', 0),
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
    # Thay vì nhân hệ số cứng, ta dùng chính trọng số của class để đánh giá sự kết hợp này.
    # Điều này giúp các class như Sát Thủ, Cung Thủ được hưởng lợi nhiều hơn.
    if item.get('crit', 0) > 0 and item.get('crit_damage', 0) > 0:
        synergy_bonus = (item['crit'] * 100 * weights.get('crit', 0)) * (item['crit_damage'] * 100 * weights.get('crit_damage', 0))
        score += synergy_bonus * 0.01 # Nhân với một hệ số nhỏ để tránh điểm số tăng quá đột biến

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