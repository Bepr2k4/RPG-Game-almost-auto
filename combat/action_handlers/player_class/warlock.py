# d:\testSomething\combat\action_handlers\player_class\warlock.py

import random
from utils.display import slow_print, BRIGHT_YELLOW, RESET, BRIGHT_RED, BRIGHT_MAGENTA
from utils.helper import clamp, roll_chance
from data.skills import SKILLS_DICT
from combat.status_effects import apply_status_effect

def _handle_skill_dark_energy_beam(actor, target, dmg, details):
    """Xử lý kỹ năng Tia Năng Lượng Hắc Ám, có cơ hội áp dụng debuff ngẫu nhiên."""
    action, prefix, color = details['action'], details['prefix'], details['color']
    skill_data = SKILLS_DICT.get(action, {})

    # Gây sát thương cơ bản
    final_dmg = int(dmg * skill_data.get('power', 1.2))
    target['hp'] = clamp(target['hp'] - final_dmg, 0, target['max_hp'])
    details['final_damage'] = final_dmg
    slow_print(f"{prefix} {color}{actor['name']} bắn một {action}, gây {final_dmg} sát thương cho {target['name']}! ({target['hp']}/{target['max_hp']} HP){RESET}")

    # Xử lý logic áp dụng debuff ngẫu nhiên
    random_debuff_data = skill_data.get('random_debuff')
    if random_debuff_data and roll_chance(random_debuff_data.get('chance', 0)):
        debuff_pool = random_debuff_data.get('pool', [])
        if debuff_pool:
            chosen_debuff = random.choice(debuff_pool)
            # Thời gian hiệu lực mặc định là 3 lượt
            apply_status_effect(target, chosen_debuff, 3, owner=actor, actor_type=details['actor_type'])
            slow_print(f"   -> {BRIGHT_MAGENTA}Năng lượng hắc ám ngưng tụ, ngẫu nhiên áp đặt lời nguyền lên {target['name']}!{RESET}")

def _handle_skill_loi_nguyen_suy_yeu(actor, target, dmg, details):
    """Xử lý kỹ năng Lời Nguyền Suy Yếu."""
    # Logic áp dụng hiệu ứng đã được xử lý tự động qua 'applies_effect'
    slow_print(f"{details['prefix']} {details['color']}{actor['name']} niệm {details['action']}, làm suy yếu phòng thủ của {target['name']}!{RESET}")

def _handle_skill_bung_no_nguyen_rua(actor, target, dmg, details):
    """
    Xử lý kỹ năng Bùng Nổ Nguyền Rủa, kích nổ tất cả các debuff trên mục tiêu.
    """
    action, prefix, color = details['action'], details['prefix'], details['color']
    skill_data = SKILLS_DICT.get(action, {})
    
    from data.status_effects_data import STATUS_EFFECTS_DATA
    
    # SỬA LỖI: Chỉ kích nổ các hiệu ứng gây sát thương theo thời gian (DoT), không kích nổ 'Suy Yếu' (stat_mod)
    # Điều này giúp phân định rõ vai trò của Bùng Nổ Nguyền Rủa và Kích Nổ Suy Yếu.
    debuffs_to_detonate = [eff for eff, data in target.get('status', {}).items() if STATUS_EFFECTS_DATA.get(eff, {}).get('type') == 'dot']

    if not debuffs_to_detonate:
        slow_print(f"{prefix} {color}{actor['name']} sử dụng {action}, nhưng {target['name']} không có lời nguyền nào để kích nổ!{RESET}")
        return

    slow_print(f"{prefix} {BRIGHT_RED}{actor['name']} kích hoạt {action}, các lời nguyền trên người {target['name']} trở nên bất ổn!{RESET}")

    total_bonus_damage = 0
    debuff_count = len(debuffs_to_detonate)
    
    # Sát thương cơ bản của kỹ năng
    base_skill_damage = int(dmg * skill_data.get('power', 1.0))

    # Tính sát thương cộng thêm từ mỗi debuff
    for debuff_name in debuffs_to_detonate:
        effect_data = STATUS_EFFECTS_DATA.get(debuff_name, {})
        display_name = effect_data.get('name', debuff_name)
        bonus_per_debuff = int(base_skill_damage * 0.5) # Mỗi debuff tăng 50% sát thương cơ bản
        total_bonus_damage += bonus_per_debuff
        slow_print(f"   -> Lời nguyền {display_name} phát nổ, cộng thêm {BRIGHT_RED}{bonus_per_debuff}{RESET} sát thương!")
        del target['status'][debuff_name] # Xóa debuff

    final_damage = base_skill_damage + total_bonus_damage
    target['hp'] = clamp(target['hp'] - final_damage, 0, target['max_hp'])
    slow_print(f"   -> {BRIGHT_MAGENTA}Tổng cộng gây {final_damage} sát thương Hắc Ám lên {target['name']}!{RESET}")

def _handle_skill_hap_thu_sinh_luc(actor, target, dmg, details):
    """Xử lý kỹ năng Hấp Thụ Sinh Lực."""
    action, prefix, color = details['action'], details['prefix'], details['color']
    skill_data = SKILLS_DICT.get(action, {})
    final_dmg = int(dmg * skill_data.get('power', 1.1))
    target['hp'] = clamp(target['hp'] - final_dmg, 0, target['max_hp'])
    details['final_damage'] = final_dmg
    
    lifesteal_amount = int(final_dmg * 0.5) # Hút 50% sát thương
    actor['hp'] = clamp(actor['hp'] + lifesteal_amount, 0, actor['max_hp'])
    
    slow_print(f"{prefix} {color}{actor['name']} dùng {action}, gây {final_dmg} sát thương và hút {lifesteal_amount} sinh lực!{RESET}")

def _handle_skill_gat_hon(actor, target, dmg, details):
    """Placeholder for Gặt Hồn."""
    slow_print(f"{details['prefix']} {details['color']}{actor['name']} dùng {details['action']}!{RESET}")

def _handle_skill_nguyen_rua_phan_ra(actor, target, dmg, details):
    """Xử lý kỹ năng Nguyền Rủa Phân Rã."""
    # Logic áp dụng hiệu ứng đã được xử lý tự động
    slow_print(f"{details['prefix']} {details['color']}{actor['name']} niệm {details['action']}, khiến {target['name']} bị phân rã!{RESET}")

def _handle_skill_kich_no_suy_yeu(actor, target, dmg, details):
    """
    Handler riêng cho Kích Nổ Suy Yếu.
    Kích nổ hiệu ứng 'weakened' trên mục tiêu.
    """
    action, prefix, color = details['action'], details['prefix'], details['color']
    skill_data = SKILLS_DICT.get(action, {})
    detonate_data = skill_data.get('detonates_effect')

    if target.get('status') and detonate_data and detonate_data['name'] in target['status']:
        effect_instance = target['status'][detonate_data['name']]
        stacks = effect_instance.get('stacks', 1)
        
        damage_per_stack = detonate_data.get('damage_per_stack', 0.8)
        bonus_damage = int(dmg * skill_data.get('power', 0.5) * stacks * damage_per_stack)
        total_damage = int(dmg * skill_data.get('power', 0.5)) + bonus_damage
        
        slow_print(f"{prefix} {BRIGHT_RED}{actor['name']} kích nổ {stacks} cộng dồn Suy Yếu trên người {target['name']}!{RESET}")
        target['hp'] = clamp(target['hp'] - total_damage, 0, target['max_hp'])
        slow_print(f"   -> {BRIGHT_MAGENTA}Gây {total_damage} sát thương Hắc Ám ({bonus_damage} từ cộng dồn)!{RESET}")
        del target['status'][detonate_data['name']] # Xóa hiệu ứng sau khi kích nổ
    else:
        slow_print(f"{prefix} {color}{actor['name']} sử dụng {action}, nhưng {target['name']} không có hiệu ứng Suy Yếu để kích nổ!{RESET}")