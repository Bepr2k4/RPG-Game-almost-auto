# d:\testSomething\combat\combat_utils.py

import random
from utils.display import slow_print, BRIGHT_MAGENTA, RESET, BRIGHT_YELLOW, BRIGHT_CYAN, ITALIC
from utils.helper import clamp, roll_chance

# Cấu trúc dữ liệu mới để định nghĩa các loại linh thú
SUMMON_TEMPLATES = {
    "Linh Hồn": {
        'base_hp_ratio': 0.4, 'base_atk_ratio': 0.6, 'base_def_ratio': 0.3,
        'skills': [{'name': 'Tấn Công Phép Thuật', 'level': 1, 'xp': 0}]
    },
    "Ảo Ảnh": {
        'base_hp_ratio': 0.3, 'base_atk_ratio': 0.4, 'base_def_ratio': 0.8,
        'skills': [{'name': 'Khiên Năng Lượng', 'level': 1, 'xp': 0}, {'name': 'Né Tránh Hoàn Hảo', 'level': 1, 'xp': 0}]
    }
    # Thêm các loại linh thú khác ở đây
}



def get_xp_for_skill_level(level):
    """Tính toán XP cần thiết để kỹ năng lên cấp."""
    base_xp = 15
    exponent = 1.3
    return int(base_xp * (level ** exponent))

def _apply_skill_upgrades(actor, skill_name, initial_params):
    """
    Hàm chung để đọc và áp dụng các nâng cấp từ level_up_bonuses.
    Trả về một dictionary chứa các giá trị đã được điều chỉnh.
    """
    params = initial_params.copy()
    used_skill_obj = next((s for s in actor.get('skills', []) if isinstance(s, dict) and s.get('name') == skill_name), None)
    if not used_skill_obj:
        return params

    upgrades = used_skill_obj.get('upgrades', [])
    if not upgrades:
        return params

    for upgrade in upgrades:
        upgrade_type = upgrade.get('type')
        value = upgrade.get('value')

        if upgrade_type == 'increase_power':
            params['power_multiplier'] = params.get('power_multiplier', 1.0) + value
        elif upgrade_type == 'increase_crit':
            params['crit_chance_bonus'] = params.get('crit_chance_bonus', 0.0) + value
        elif upgrade_type == 'increase_stun_chance':
            params['stun_chance'] = params.get('stun_chance', 0.0) + value
        elif upgrade_type == 'increase_focus_dmg':
            params['bonus_per_point'] = params.get('bonus_per_point', 0.0) + value
        elif upgrade_type == 'add_armor_shred':
            params['armor_shred_chance'] = params.get('armor_shred_chance', 0.0) + value
        elif upgrade_type == 'increase_combo_dmg':
            params['bonus_dmg_per_point'] = params.get('bonus_dmg_per_point', 0.0) + value
        elif upgrade_type == 'bleed_on_full_focus':
            params['bleed_chance'] = params.get('bleed_chance', 0.0) + value
        elif upgrade_type == 'increase_execute_threshold':
            params['execute_threshold'] = value # Đây là một giá trị đặt trực tiếp, không phải cộng thêm
        elif upgrade_type == 'lifesteal_on_execute':
            params['lifesteal_ratio'] = params.get('lifesteal_ratio', 0.0) + value
        # Thêm các loại nâng cấp khác ở đây

    return params

def level_up_skill(player, skill_name):
    """
    Kiểm tra và xử lý việc lên cấp cho một kỹ năng.
    Kích hoạt tiến hóa khi đạt cấp 10.
    """
    from data.skill_evolutions import SKILL_EVOLUTIONS
    from player.ai import ai_choose_skill_evolution

    target_skill = next((s for s in player.get('skills', []) if s.get('name') == skill_name), None)

    if not target_skill:
        return

    # Kiểm tra xem kỹ năng đã đạt cấp tối đa hoặc đã tiến hóa chưa
    if target_skill.get('evolution'):
        return

    current_level = target_skill.get('level', 1)
    xp_needed = get_xp_for_skill_level(current_level)

    # SỬA LỖI: Sử dụng vòng lặp while để xử lý việc lên nhiều cấp cùng lúc
    while target_skill.get('xp', 0) >= xp_needed:
        target_skill['xp'] -= xp_needed
        target_skill['level'] += 1
        current_level = target_skill['level']

        slow_print(f"\n{BRIGHT_MAGENTA}✨ [KỸ NĂNG TIẾN TRIỂN] Kỹ năng '{skill_name}' đã đạt cấp {current_level}! ✨{RESET}")

        # --- ÁP DỤNG NÂNG CẤP CỘT MỐC ---
        from data.skills import SKILLS_DICT # Import cục bộ
        skill_data = SKILLS_DICT.get(skill_name)
        if skill_data and 'level_up_bonuses' in skill_data:
            bonuses_for_level = skill_data['level_up_bonuses'].get(current_level)
            if bonuses_for_level:
                # Hiện tại, giả sử AI luôn chọn bonus đầu tiên
                # Trong tương lai, có thể thêm logic để AI lựa chọn
                chosen_bonus = bonuses_for_level[0]
                if 'upgrades' not in target_skill:
                    target_skill['upgrades'] = []
                target_skill['upgrades'].append(chosen_bonus)
                slow_print(f"  -> {BRIGHT_CYAN}[CỘT MỐC] Đã mở khóa nâng cấp: {chosen_bonus['desc']}{RESET}")


        # --- LOGIC TIẾN HÓA KỸ NĂNG MỚI ---
        base_skill_name = target_skill.get('base_skill', skill_name)
        if base_skill_name in SKILL_EVOLUTIONS:
            evo_data = SKILL_EVOLUTIONS[base_skill_name]
            level_req = evo_data.get('level_req', 10) # Mặc định cấp 10 nếu không có
            challenge_func = evo_data.get('challenge')
            evolution_choices = evo_data.get('evolutions')

            # 1. Kiểm tra xem đã đến lúc tiến hóa chưa
            if current_level >= level_req and challenge_func and evolution_choices:
                # 2. Kiểm tra xem đã hoàn thành thử thách chưa
                if challenge_func(player):
                    slow_print(f"{BRIGHT_YELLOW}*** Kỹ năng '{skill_name}' đã đạt đến ngưỡng sức mạnh tối thượng và hoàn thành thử thách! Thời khắc tiến hóa đã đến! ***{RESET}")

                    # 3. AI chọn một nhánh tiến hóa
                    chosen_evo_name = ai_choose_skill_evolution(player, evolution_choices)
                    chosen_evo_data = evolution_choices[chosen_evo_name]
                    mods = chosen_evo_data.get('mods', {})

                    slow_print(f"{BRIGHT_CYAN}[AI Quyết định] {player['name']} đã chọn con đường '{chosen_evo_name}' cho kỹ năng của mình!{RESET}")
                    slow_print(f"  -> {ITALIC}{chosen_evo_data['description']}{RESET}")

                    # 4. Áp dụng các thay đổi vào kỹ năng
                    original_name = target_skill['name']
                    target_skill['name'] = mods.get('name', original_name)
                    target_skill['evolution'] = chosen_evo_name
                    # Lưu toàn bộ các thay đổi vào đối tượng kỹ năng để có thể áp dụng sau này
                    target_skill['mods'] = mods

                    slow_print(f"\n{BRIGHT_MAGENTA}✨ Kỹ năng '{original_name}' đã tiến hóa thành '{target_skill['name']}'! ✨{RESET}")

                    # Dừng việc lên cấp sau khi tiến hóa để tránh các logic không mong muốn
                    break
                else:
                    # Thông báo cho người chơi về thử thách nếu chưa hoàn thành
                    ai_goal_desc = evo_data.get('ai_goal', {}).get('desc', 'hoàn thành một thử thách bí ẩn')
                    slow_print(f"{BRIGHT_CYAN}[GỢI Ý] Để tiến hóa '{skill_name}', {player['name']} cần {ai_goal_desc}.{RESET}")

        xp_needed = get_xp_for_skill_level(current_level)

def level_up_pet(pet):
    """
    Hàm mới để xử lý việc lên cấp cho linh thú.
    """
    xp_needed = pet['level'] * 20 # Ví dụ: cần 20 XP mỗi cấp
    if pet.get('xp', 0) >= xp_needed:
        pet['xp'] -= xp_needed
        pet['level'] += 1
        # Tăng chỉ số cơ bản khi lên cấp
        pet['base_attack'] += 2
        pet['base_defense'] += 1
        pet['max_hp'] += 10 # Tăng máu tối đa
        # Hồi đầy máu khi lên cấp
        pet['hp'] = pet['max_hp']
        slow_print(f"\n{BRIGHT_CYAN}🐾 [LINH THÚ TIẾN TRIỂN] {pet['name']} đã đạt cấp {pet['level']}! 🐾{RESET}")

def gain_resource(actor, resource_name, amount, color=BRIGHT_CYAN):
    """Hàm tiện ích mới để cộng tài nguyên và hiển thị thông báo."""
    from combat.status_effects import apply_status_effect # Import cục bộ
    if amount > 0:
        current_amount = actor.get(resource_name, 0)
        new_amount = clamp(current_amount + amount, 0, 100) # Giới hạn là 100
        actor[resource_name] = new_amount
        slow_print(f"   -> {color}{actor['name']} nhận được {amount} {resource_name.replace('_', ' ').title()}! (Tổng: {new_amount}){RESET}")

        # --- Cơ chế mới cho Chiến binh: Kích hoạt Cuồng Nộ ---
        if resource_name == 'rage' and new_amount >= 50 and 'berserk' not in actor.get('status', {}):
            apply_status_effect(actor, 'berserk', 3, owner=actor) # 3 lượt để đảm bảo tồn tại trong 2 lượt của người chơi
            # Không reset Nộ ở đây, sẽ reset khi hiệu ứng hết hạn



def _generic_skill_handler(actor, target, base_dmg, details):
    """
    Một handler chung cho các kỹ năng chưa có logic riêng.
    Nó sẽ kiểm tra loại kỹ năng và gọi các handler chung hơn nếu có thể.
    """
    from data.skills import SKILLS_DICT
    from combat.action_handlers import generic_skills

    skill_data = SKILLS_DICT.get(details['action'], {})
    skill_type = skill_data.get('type')

    if skill_type == 'buff':
        generic_skills._handle_skill_buff(actor, target, base_dmg, details)
    else:
        slow_print(f"{details['prefix']} {actor['name']} sử dụng {details['action']} nhưng chưa có hiệu ứng đặc biệt.")

def _handle_resource_consumption(actor, skill_data, details):
    """
    Xử lý tiêu thụ tài nguyên (mana, rage, focus, etc.) cho một kỹ năng.
    Trả về True nếu không đủ tài nguyên, False nếu đủ.
    """
    consumes_data = skill_data.get('consumes')
    generates_data = skill_data.get('generates')

    # 1. Kiểm tra xem có đủ tài nguyên để tiêu thụ không
    if consumes_data:
        # SỬA LỖI: Xử lý cả trường hợp có 'cost' và không có 'cost' (tiêu thụ toàn bộ)
        cost = consumes_data.get('cost')
        if cost is not None: # Nếu kỹ năng có chi phí cố định
            resource_name = consumes_data.get('resource')
            current_resource = actor.get(resource_name, 0)

            if current_resource < cost:
                slow_print(f"{details['prefix']} {details['color']}{actor['name']} không đủ {resource_name.replace('_', ' ').title()} để dùng {details['action']}!{RESET}")
                return True # Không đủ tài nguyên
        # Không cần kiểm tra cho kỹ năng tiêu thụ toàn bộ, vì handler của nó sẽ tự xử lý (ví dụ: dùng khi có > 0 điểm)

    # 2. Nếu đủ, hoặc không cần tiêu thụ, thì tiến hành tiêu thụ và tạo tài nguyên
    if consumes_data:
        # SỬA LỖI: Chỉ xử lý tiêu thụ cho các kỹ năng có chi phí cố định.
        # Các kỹ năng tiêu thụ toàn bộ (scaling) sẽ được xử lý trong handler riêng của chúng.
        if 'cost' in consumes_data:
            cost = consumes_data['cost']
            resource_name = consumes_data['resource']
            actor[resource_name] = clamp(actor.get(resource_name, 0) - cost, 0, actor.get(f'max_{resource_name}', 100))
            if cost > 0:
                slow_print(f"   -> {BRIGHT_YELLOW}{actor['name']} tiêu thụ {cost} {resource_name.replace('_', ' ').title()}. (Còn lại: {actor[resource_name]}){RESET}")

    if generates_data:
        resource_name = generates_data.get('resource')
        value = generates_data.get('value', 0)
        if resource_name and value > 0:
            gain_resource(actor, resource_name, value)

    return False # Đủ tài nguyên

def create_new_summon(player, summon_type, level):
    """
    Hàm tạo một linh thú mới với các chỉ số cơ bản.
    Đây là một placeholder và cần được mở rộng với logic cụ thể cho từng loại linh thú.
    """
    template = SUMMON_TEMPLATES.get(summon_type, SUMMON_TEMPLATES["Linh Hồn"]) # Mặc định là Linh Hồn

    # --- CẢI TIẾN: Tích hợp "Sức mạnh Giao ước" ---
    pact_strength_multiplier = player.get('pact_strength', 1.0)

    # Chỉ số cơ bản của linh thú sẽ phụ thuộc vào cấp độ người chơi và sức mạnh triệu hồi
    summon_hp = int((player.get('max_hp', 100) * template['base_hp_ratio']) * pact_strength_multiplier)
    summon_attack = int((player.get('attack', 10) * template['base_atk_ratio'] + player.get('summoning_power', 0) * 0.5) * pact_strength_multiplier)
    summon_defense = int((player.get('defense', 5) * template['base_def_ratio']) * pact_strength_multiplier)

    return {
        'name': f"{summon_type} của {player['name']}",
        'class': f'Linh Thú {summon_type}', # Thêm class cho linh thú
        'hp': summon_hp, 'max_hp': summon_hp,
        'attack': summon_attack, 'defense': summon_defense,
        'base_attack': summon_attack, 'base_defense': summon_defense,
        'is_summon': True, 'status': {},
        'skills': template.get('skills', [{'name': 'attack', 'level': 1, 'xp': 0}]), # Lấy kỹ năng từ template
        'level': level, 'xp': 0
    }

def create_spirit(player, level):
    """Tạo một linh thú loại Spirit."""
    return create_new_summon(player, "Linh Hồn", level) # Sử dụng tên nhất quán

def create_phantasm(player, level):
    """Tạo một linh thú loại Phantasm (Ảo Ảnh)."""
    return create_new_summon(player, "Ảo Ảnh", level)

def create_minion(owner_monster, minion_type="Đệ tử"):
    """
    Hàm tạo một đệ tử (minion) cho quái vật.
    """
    # Chỉ số của đệ tử sẽ yếu hơn quái vật chủ
    minion_hp = int(owner_monster.get('max_hp', 50) * 0.3) # 30% máu của chủ
    minion_attack = int(owner_monster.get('attack', 10) * 0.5) # 50% tấn công của chủ
    minion_defense = int(owner_monster.get('defense', 5) * 0.4) # 40% phòng thủ của chủ

    return {
        'name': f"{minion_type} của {owner_monster['name']}",
        'hp': minion_hp, 'max_hp': minion_hp,
        'attack': minion_attack, 'defense': minion_defense,
        'base_attack': minion_attack, 'base_defense': minion_defense,
        'is_summon': True, # Đánh dấu là đệ tử/linh thú
        'status': {},
        'skills': [{'name': 'attack', 'level': 1, 'xp': 0}],
        'level': owner_monster.get('level', 1),
        'xp': 0
    }