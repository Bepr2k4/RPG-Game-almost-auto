import random
from collections import defaultdict
from data.skills import SKILLS_DICT # Import để lấy thông tin skill

# --- Helper function for AI ---
def _is_skill_usable(monster, skill_name):
    """Kiểm tra xem kỹ năng có đang trong thời gian hồi chiêu hay không."""
    return skill_name not in monster.get('skill_cooldowns', {})


# --- Helper function for AI ---
def monster_choose_action(monster, player, game_mode='farm'):
    """Monster AI: quyết định hành động dựa trên "Tính Cách" và "Trạng Thái Tinh Thần"."""
    # --- Lọc ra các kỹ năng có thể sử dụng ---
    usable_skills = [
        s for s in monster.get('skills', []) 
        if s['name'] != 'attack' and _is_skill_usable(monster, s['name']) and SKILLS_DICT.get(s['name'], {}).get('cost', 0) <= monster.get('mana', 0)
    ]

    # Ghi nhớ hành động của người chơi
    if player.get('last_action'):
        monster['tactics'][player['last_action']] += 1

    # Lấy thông tin trận đấu
    monster_type = monster.get('type')
    hp_percent = monster['hp'] / monster['max_hp']
    player_hp_percent = player['hp'] / player['max_hp']
    num_summons = len(player.get('summons', []))

    # --- LOGIC RIÊNG CHO BOSS ---
    if monster.get('is_boss'):
        is_enraged = hp_percent < 0.3
        special_skill_chance = 0.9 if is_enraged else 0.8
        if is_enraged:
            print(f"[AI Quái] {monster['name']} gầm lên, trở nên điên cuồng hơn!")

        most_used_player_skill = max(monster['tactics'], key=monster['tactics'].get, default=None)
        if most_used_player_skill and monster['tactics'][most_used_player_skill] > 3:
            defensive_skills = [s for s in usable_skills if s.get('effect_tag') == 'self_buff_atk_def']
            if defensive_skills and random.random() < 0.8:
                return random.choice(defensive_skills)['effect_tag']
            return 'attack'

        boss_skills = usable_skills
        summon_skill = next((s for s in boss_skills if s.get('effect_tag') == 'summon_elite_minion'), None)
        if summon_skill and len(monster.get('summons', [])) < 2 and random.random() < 0.6:
            return summon_skill['effect_tag']

        aoe_skill = next((s for s in boss_skills if s.get('effect_tag') in ['aoe_damage', 'aoe_debuff', 'aoe_damage_dispel']), None)
        if aoe_skill and num_summons >= 1 and random.random() < 0.7:
            return aoe_skill['effect_tag']

        if boss_skills and random.random() < special_skill_chance:
            chosen_skill = random.choice(boss_skills)
            if chosen_skill:
                return chosen_skill['effect_tag']
        return 'attack'

    # --- LOGIC DỰA TRÊN TÍNH CÁCH & TRẠNG THÁI ---
    rage = monster.get('mindset', {}).get('rage', 0)
    if hp_percent < 0.3:
        if 'mindset' not in monster: monster['mindset'] = {}
        monster['mindset']['rage'] = monster.get('mindset', {}).get('rage', 0) + 0.2

    if monster['personality'] == 'Hiếu chiến':
        # TRẠNG THÁI "ĐIÊN CUỒNG"
        suicidal_skill = next((s for s in usable_skills if s.get('effect_tag') == 'suicidal_aoe'), None)
        if hp_percent < 0.2 + rage * 0.1 and suicidal_skill and random.random() < 0.7 + rage * 0.3:
            print(f"[AI Quái] {monster['name']} điên cuồng (Rage: {rage:.2f}), chuẩn bị TỰ HỦY!")
            return suicidal_skill['effect_tag']
        
        # HÀNH VI MẶC ĐỊNH
        damage_skills = [s for s in usable_skills if any(tag in s.get('effect_tag', '') for tag in ['damage', 'dot', 'suicidal'])]
        # Trong chế độ Chinh phục, quái Hiếu chiến sẽ gần như luôn tấn công
        aggression_chance = 0.9 if game_mode == 'conquest' else 0.75
        if damage_skills and random.random() < aggression_chance:
            print(f"[AI Quái] {monster['name']} hiếu chiến, tung đòn tấn công mạnh!")
            return random.choice(damage_skills)['effect_tag']

    elif monster['personality'] == 'Nhát gan':
        # TRẠNG THÁI "HOẢNG SỢ"
        flee_skill = next((s for s in usable_skills if s.get('effect_tag') == 'flee'), None)
        if hp_percent < 0.25 and flee_skill and random.random() < 0.7:
            print(f"[AI Quái] {monster['name']} hoảng sợ, tìm cách BỎ CHẠY!")
            return flee_skill['effect_tag']
        
        # HÀNH VI MẶC ĐỊNH
        defensive_or_debuff_skills = [s for s in usable_skills if s.get('effect_tag') in ["self_buff_atk_def", "reduce_atk", "stun_target", "fear"]]
        if defensive_or_debuff_skills and random.random() < 0.6:
            print(f"[AI Quái] {monster['name']} nhát gan, sử dụng kỹ năng phòng thủ/khống chế!")
            return random.choice(defensive_or_debuff_skills)['effect_tag']
        
        print(f"[AI Quái] {monster['name']} quá sợ hãi và chỉ biết phòng thủ!")
        return 'defend'

    elif monster['personality'] == 'Tinh ranh':
        monster_skills = usable_skills

        # TRẠNG THÁI "PHÁ HOẠI" (khi người chơi có buff)
        player_has_buffs = any(eff in player.get('status', {}) for eff in ['atk_up', 'def_up', 'crit_boost', 'regen', 'stealth'])
        # Sửa lỗi: Tìm kỹ năng có tag 'aoe_damage_dispel'
        dispel_skills = [s for s in monster_skills if 'dispel' in s.get('effect_tag', '') or s.get('effect_tag') == 'aoe_damage_dispel']
        if player_has_buffs and dispel_skills and random.random() < 0.75:
            print(f"[AI Quái] {monster['name']} nhận thấy {player['name']} đang được cường hóa và tìm cách phá vỡ nó!")
            return random.choice(dispel_skills)['effect_tag']

        # TRẠNG THÁI "CƠ HỘI" (khi người chơi yếu máu)
        single_target_damage_skills = [s for s in monster_skills if s.get('effect_tag') in ['physical_damage', 'magic_damage', 'lifesteal', 'dot_bleed', 'dot_burn']]
        if player_hp_percent < 0.3 and single_target_damage_skills and random.random() < 0.7:
            # Trong chế độ Chinh phục, quái Tinh ranh sẽ ưu tiên kết liễu người chơi hơn là linh thú
            if game_mode == 'conquest' and player['hp'] / player['max_hp'] < 0.3:
                print(f"[AI Quái] {monster['name']} thấy {player['name']} yếu, nhắm vào để kết liễu!")
            return random.choice(single_target_damage_skills)['effect_tag']

        # HÀNH VI MẶC ĐỊNH
        aoe_skills = [s for s in monster_skills if s.get('effect_tag') in ['aoe_damage', 'aoe_debuff', 'aoe_damage_dispel']]
        if num_summons >= 2 and aoe_skills and random.random() < 0.6:
            print(f"[AI Quái] {monster['name']} thấy nhiều mục tiêu, tung AoE!")
            return random.choice(aoe_skills)['effect_tag']
        
        mark_skills = [s for s in monster_skills if s.get('effect_tag') == 'mark_for_death'] # Giả sử có skill tag mới
        has_summons = len(monster.get('summons', [])) > 0
        if has_summons and mark_skills and random.random() < 0.6:
            print(f"[AI Quái] {monster['name']} ra hiệu cho đồng bọn, đánh dấu {player['name']}!")
            return random.choice(mark_skills)['effect_tag']

        if any(eff in player.get('status', {}) for eff in ['weakened', 'cursed', 'bleeding', 'burn']) and random.random() < 0.6:
            damage_skills_to_exploit = [s for s in monster_skills if any(tag in s.get('effect_tag', '') for tag in ['damage', 'dot', 'lifesteal'])]
            if damage_skills_to_exploit:
                print(f"[AI Quái] {monster['name']} thấy {player['name']} yếu ớt, tung đòn hiểm!")
                return random.choice(damage_skills_to_exploit)['effect_tag']

        if monster_skills and random.random() < 0.6:
            return random.choice(monster_skills)['effect_tag']

    # --- LOGIC DỰA TRÊN LOẠI (FALLBACK) ---
    if monster_type in ["Eldritch", "Abyssal"] and monster['personality'] == 'Bình thường':
        chance_to_use_ability = 0.4 + (1 - hp_percent) * 0.4
        if random.random() < chance_to_use_ability:            
            non_attack_skills = usable_skills
            if non_attack_skills:
                return random.choice(non_attack_skills)['effect_tag']
            
    elif monster_type in ["Mechanical", "Necrotic"] and monster['personality'] == 'Bình thường':
        tactical_effect_tags = ['reduce_atk', 'armor_shred', 'dot_bleed', 'stun_target']
        tactical_skills = [s for s in usable_skills if s.get('effect_tag') in tactical_effect_tags]
        if tactical_skills and random.random() < 0.5:
            return random.choice(tactical_skills)['effect_tag']
    
    elif monster_type in ["Fungal", "Electric"] and monster['personality'] == 'Bình thường':
        support_effect_tags = ['self_buff_atk_def', 'aoe_debuff', 'summon_minion']
        support_skills = [s for s in usable_skills if s.get('effect_tag') in support_effect_tags]
        if support_skills and random.random() < 0.5:
            return random.choice(support_skills)['effect_tag']

    return 'attack'


def monster_choose_target(monster, player, game_mode='farm'):
    """Monster AI: chọn mục tiêu thông minh hơn, có cân nhắc đến tính cách."""
    player_hp_percent = player['hp'] / player['max_hp']
    personality = monster.get('personality')

    # Nếu quái vật bị khiêu khích, nó phải tấn công người khiêu khích
    if 'taunted' in monster.get('status', {}) and monster['status']['taunted'].get('taunter'):
        return monster['status']['taunted']['taunter'], monster['status']['taunted']['taunter']['name']

    # Tạo danh sách các mục tiêu tiềm năng (player và summons) còn sống
    all_targets = [p for p in [player] + player.get('summons', []) if p['hp'] > 0]

    # Lọc bỏ các mục tiêu đang tàng hình
    potential_targets = [t for t in all_targets if 'stealth' not in t.get('status', {})]
    if not potential_targets:
        # Nếu không có mục tiêu, quái vật sẽ tự buff hoặc làm hành động khác thay vì không làm gì
        print(f"[AI Quái] {monster['name']} không tìm thấy mục tiêu nào, quyết định tự cường hóa!")
        return None, "Không có mục tiêu" # Không còn mục tiêu nào hợp lệ

    # --- Logic chọn mục tiêu dựa trên tính cách ---
    # Quái "Hiếu chiến" có xu hướng bỏ qua linh thú và tấn công thẳng vào người chơi
    aggression_chance = 0.9 if game_mode == 'conquest' else 0.7
    if personality == 'Hiếu chiến' and player in potential_targets and random.random() < aggression_chance:
        return player, player['name']

    # Quái "Nhát gan" ưu tiên tấn công các mục tiêu yếu hơn (linh thú) để giảm thiểu rủi ro
    alive_summons = [s for s in player.get('summons', []) if s['hp'] > 0 and s in potential_targets]
    if personality == 'Nhát gan' and alive_summons and random.random() < 0.8:
        chosen_summon = random.choice(alive_summons)
        return chosen_summon, chosen_summon['name']
    
    # Ưu tiên mục tiêu bị đánh dấu (bởi chính nó hoặc đồng bọn)
    # Sửa 'marked_by_summoner' thành một tag chung hơn như 'marked_for_death' để logic nhất quán
    marked_by_summoner_target = next((t for t in potential_targets if 'marked_for_death' in t.get('status', {})), None)
    if marked_by_summoner_target:
        # Tăng thêm một chút "thông minh" cho AI: quái sẽ tập trung vào mục tiêu bị đánh dấu
        print(f"[AI Quái] {monster['name']} tập trung vào mục tiêu đã bị đánh dấu: {marked_by_summoner_target['name']}!")
        return marked_by_summoner_target, marked_by_summoner_target['name']

    # --- Logic chọn mục tiêu chung (cho quái "Tinh ranh" và "Bình thường") ---
    # 1. Ưu tiên mục tiêu yếu máu nhất (dễ kết liễu) - Quái "Tinh ranh" rất giỏi việc này
    weakest_target = min(potential_targets, key=lambda t: t['hp'])
    finish_him_chance = 0.8 if personality == 'Tinh ranh' else 0.6
    if weakest_target['hp'] / weakest_target['max_hp'] < 0.3 and random.random() < finish_him_chance:
        return weakest_target, weakest_target['name']

    # 2. Ưu tiên mục tiêu đang bị debuff (tận dụng)
    debuffed_targets = [t for t in potential_targets if t.get('status') and any(effect in t['status'] for effect in ['bleeding', 'burn', 'weakened', 'cursed'])]
    if debuffed_targets and random.random() < 0.5:
        chosen_target = random.choice(debuffed_targets)
        return chosen_target, chosen_target['name']

    # 3. Ưu tiên mục tiêu gây sát thương cao (nguy hiểm nhất)
    high_threat_targets = [t for t in potential_targets if t.get('attack', 0) > monster['attack'] * 0.8]
    if high_threat_targets and random.random() < 0.4:
        chosen_target = random.choice(high_threat_targets)
        return chosen_target, chosen_target['name']

    # 4. Mặc định: tấn công mục tiêu ngẫu nhiên hoặc player nếu không có linh thú
    if alive_summons and random.random() < 0.5: # 50% tấn công linh thú ngẫu nhiên
        chosen_summon = random.choice(alive_summons)
        return chosen_summon, chosen_summon['name']
    
    return player, player['name'] # Mặc định tấn công player
