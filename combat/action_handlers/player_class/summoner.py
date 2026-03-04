# d:\testSomething\combat\action_handlers\player_class\summoner.py
import random
from combat.status_effects import apply_status_effect
from utils.display import slow_print, BRIGHT_RED, BRIGHT_CYAN, BRIGHT_GREEN, RESET, BRIGHT_MAGENTA
from utils.helper import clamp, roll_chance
from data.skills import SKILLS_DICT
from combat.combat_utils import _apply_skill_upgrades # Import hàm mới


def _handle_summoner_healing(actor, target, dmg, details):
    prefix, color = details['prefix'], details['color']
    heal_amount = int(actor.get('summoning_power', 0) * 1.5 + actor['level'] * 3)
    slow_print(f"{prefix} {color}{actor['name']} dùng Liên Kết Sự Sống, truyền sinh lực cho linh thú!{RESET}")
    for pet in actor.get('summons', []):
        pet['hp'] = clamp(pet['hp'] + heal_amount, 0, pet['max_hp'])
        slow_print(f"  -> {BRIGHT_CYAN}{pet['name']} được hồi {BRIGHT_GREEN}✨ {heal_amount}{RESET} HP! ({int(pet['hp'])}/{int(pet['max_hp'])} HP)")

def _handle_skill_hoi_sinh_linh_thu(actor, target, dmg, details):
    """Xử lý kỹ năng Hồi Sinh Linh Thú."""
    action, prefix, color = details['action'], details['prefix'], details['color']
    dead_summons = [s for s in actor.get('summons', []) if s['hp'] <= 0]
    if dead_summons:
        revived_pet = dead_summons[0] # Hồi sinh con đầu tiên trong danh sách
        revived_pet['hp'] = int(revived_pet['max_hp'] * 0.5) # Hồi sinh với 50% máu
        slow_print(f"{prefix} {BRIGHT_GREEN}{actor['name']} dùng {action}, đưa {revived_pet['name']} trở lại từ cõi chết!{RESET}")
    else:
        slow_print(f"{prefix} {color}{actor['name']} muốn hồi sinh nhưng không có linh thú nào gục ngã.{RESET}")

def _handle_skill_chi_huy_linh_thu(actor, target, dmg, details):
    from combat.action_handler import execute_action
    action, prefix, color = details['action'], details['prefix'], details['color']
    slow_print(f"{prefix} {BRIGHT_CYAN}{actor['name']} ra lệnh {action}, các linh thú đồng loạt tấn công!{RESET}")
    for pet in actor.get('summons', []):
        if pet['hp'] > 0:
            # Gọi trực tiếp execute_action cho mỗi linh thú
            execute_action(pet, target, 'attack', details['region'], 'SUMMON')

def _handle_skill_linh_thu_cuong_no(actor, target, dmg, details):
    action, prefix, color = details['action'], details['prefix'], details['color']
    slow_print(f"{prefix} {color}{actor['name']} gầm lên, truyền {BRIGHT_RED}Cuồng Nộ{color} cho linh thú!{RESET}")
    # Buff mạnh hơn dựa trên summoning_power
    atk_multiplier = 1.5 + (actor.get('summoning_power', 0) / 200) # Ví dụ: 100 summoning_power -> +50% -> 2.0x ATK
    for pet in actor.get('summons', []):
        apply_status_effect(pet, 'buffed', 3, owner=actor, actor_type='SUMMON')
        pet['attack'] = pet.get('base_attack', 10) * atk_multiplier

def _handle_skill_hien_te_suc_manh(actor, target, dmg, details):
    """Xử lý kỹ năng Hiến Tế Sức Mạnh."""
    action, prefix, color = details['action'], details['prefix'], details['color']
    
    if len(actor.get('summons', [])) > 0:
        # Hiến tế linh thú yếu máu nhất
        sacrificed_pet = min(actor['summons'], key=lambda p: p['hp'])
        slow_print(f"{prefix} {BRIGHT_RED}{actor['name']} thực hiện {action}, hiến tế {sacrificed_pet['name']}!{RESET}")
        sacrificed_pet['hp'] = 0 # Đánh dấu là đã chết để hệ thống dọn dẹp
        # Sửa lỗi: Xóa linh thú bị hiến tế khỏi danh sách
        actor['summons'] = [p for p in actor.get('summons', []) if p is not sacrificed_pet]

        # Cường hóa các linh thú còn lại
        remaining_summons = [p for p in actor['summons'] if p['hp'] > 0]
        if remaining_summons:
            slow_print(f"   -> Sức mạnh của nó được truyền cho các linh thú còn lại!")
            for pet in remaining_summons:
                pet['attack'] = int(pet['attack'] * 1.5) # +50% ATK
                pet['max_hp'] = int(pet['max_hp'] * 1.3) # +30% Max HP
                pet['hp'] = min(pet['hp'] + int(pet['max_hp'] * 0.3), pet['max_hp']) # Hồi máu theo % max HP mới
    else:
        slow_print(f"{prefix} {color}{actor['name']} muốn hiến tế nhưng không có linh thú nào!{RESET}")

def _handle_skill_linh_thu_cuong_hoa(actor, target, dmg, details):
    """Xử lý kỹ năng Linh Thú Cường Hóa."""
    action, prefix, color = details['action'], details['prefix'], details['color']
    if actor.get('summons'):
        target_pet = random.choice(actor['summons'])
        apply_status_effect(target_pet, 'empowered', 99, owner=actor, actor_type='SUMMON') # empowered đã có định nghĩa stat_mods
        slow_print(f"{prefix} {BRIGHT_CYAN}{actor['name']} dùng {action}, cường hóa vĩnh viễn {target_pet['name']}!{RESET}")
    else:
        slow_print(f"{prefix} {color}{actor['name']} muốn cường hóa nhưng không có linh thú nào.{RESET}")

def _handle_skill_trieu_hoi_golem(actor, target, dmg, details):
    """Xử lý kỹ năng Triệu Hồi Golem."""
    action, prefix, color = details['action'], details['prefix'], details['color']
    golem = {
        'name': 'Golem Đá', 'hp': int(actor['max_hp'] * 0.8), 'max_hp': int(actor['max_hp'] * 0.8), 
        'attack': int(actor['summoning_power'] * 0.5), 'base_attack': int(actor['summoning_power'] * 0.5),
        'defense': int(actor['summoning_power'] * 0.8), 'base_defense': int(actor['summoning_power'] * 0.8),
        'is_summon': True, 'status': {}, 'morale': {'fear': 0, 'madness': 0, 'resolve': 20}, 'skills': [],
        'level': 1, 'xp': 0
    }
    actor['summons'].append(golem)
    slow_print(f"{prefix} {BRIGHT_GREEN}{actor['name']} dùng {action}, mặt đất rung chuyển và một Golem Đá trỗi dậy!{RESET}")

def _handle_skill_roi_linh_hon(actor, target, dmg, details):
    """Xử lý kỹ năng Roi Linh Hồn, gây sát thương dựa trên summoning_power."""
    action, prefix, color, skill_level = details['action'], details['prefix'], details['color'], details['skill_level']
    
    # --- TÍNH TOÁN SÁT THƯƠNG TỔNG HỢP ---
    class_stat_bonus = 1.0 + (actor.get('pact_strength', 1.0) - 1.0) * 0.3
    skill_power = SKILLS_DICT.get(action, {}).get('power', 0.5)
    level_bonus = (skill_level - 1) * 0.05
    # Sát thương của Roi Linh Hồn được cộng thêm trực tiếp từ summoning_power
    bonus_from_summon_power = actor.get('summoning_power', 0) * 0.5
    final_dmg = max(1, int(dmg * class_stat_bonus * skill_power * (1 + level_bonus) + bonus_from_summon_power))

    target['hp'] = clamp(target['hp'] - final_dmg, 0, target['max_hp'])
    apply_status_effect(target, 'marked_by_summoner', 2, owner=actor, actor_type=details['actor_type'])
    slow_print(f"{prefix} {color}{actor['name']} quất {action}, gây {final_dmg} sát thương và đánh dấu {target['name']}! ({target['hp']}/{target['max_hp']} HP){RESET}")
