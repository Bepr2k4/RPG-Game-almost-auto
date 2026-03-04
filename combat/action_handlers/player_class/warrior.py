# d:\testSomething\combat\action_handlers\player_class\warrior.py

from utils.display import slow_print, BRIGHT_YELLOW, RESET, BRIGHT_RED, BRIGHT_CYAN
from utils.helper import roll_chance, clamp
from combat.status_effects import apply_status_effect
from data.skills import SKILLS_DICT
from combat.combat_utils import _handle_resource_consumption # Import hàm chung từ vị trí mới
from combat.combat_utils import _apply_skill_upgrades # Import hàm mới

def _handle_skill_shield_bash(actor, target, dmg, details):
    """Xử lý kỹ năng Khiên Kích của Chiến binh."""
    action, prefix, color, skill_level = details['action'], details['prefix'], details['color'], details['skill_level']
    skill_data = SKILLS_DICT.get(action, {})

    # --- Xử lý tiêu thụ Rage ---
    if _handle_resource_consumption(actor, skill_data, details):
        return # Dừng lại nếu không đủ Rage, kỹ năng không được thực thi và không vào cooldown
    else: # Chỉ thực thi nếu đủ tài nguyên, sau đó luồng sẽ tiếp tục để áp dụng cooldown
        # Hệ số thưởng từ việc tiêu thụ Rage
        rage_power_multiplier = actor.get('rage_power', 1.0)
        consumes_data = skill_data.get('consumes', {})
        rage_bonus_multiplier = 1.0 # Bắt đầu với 1.0
        if consumes_data:
            rage_bonus_multiplier += consumes_data.get('bonus', 0) * rage_power_multiplier # Khuếch đại bonus bằng Rage Power

        # --- SỬ DỤNG HÀM MỚI ĐỂ LẤY BONUS TỪ NÂNG CẤP ---
        initial_params = {
            'power_multiplier': rage_bonus_multiplier, # Truyền rage_bonus_multiplier hiện tại để cộng dồn
            'stun_chance': 0.2 + skill_level * 0.02 # Tỉ lệ choáng cơ bản
        }
        upgraded_params = _apply_skill_upgrades(actor, action, initial_params)
        
        rage_bonus_multiplier = upgraded_params['power_multiplier']
        stun_chance = upgraded_params['stun_chance']

        # --- TÍNH TOÁN SÁT THƯƠNG TỔNG HỢP ---
        class_stat_bonus = 1.0 + (actor.get('rage_power', 1.0) - 1.0) * 0.4
        skill_power = skill_data.get('power', 1.2)
        level_bonus = (skill_level - 1) * 0.05

        # Tính sát thương cuối cùng
        final_dmg = max(1, int(dmg * class_stat_bonus * skill_power * (1 + level_bonus) * rage_bonus_multiplier))
        
        target['hp'] = clamp(target['hp'] - final_dmg, 0, target['max_hp'])
        details['final_damage'] = final_dmg # Cập nhật sát thương cuối cùng để tính Nộ
        slow_print(f"{prefix} {color}{actor['name']} dùng {action}, gây {final_dmg} sát thương cho {target['name']}! ({target['hp']}/{target['max_hp']} HP){RESET}")

        if roll_chance(stun_chance):
            apply_status_effect(target, 'stun', 1, owner=actor, actor_type=details['actor_type'])
            slow_print(f"   -> {BRIGHT_YELLOW}{target['name']} bị choáng bởi cú đập khiên!{RESET}")

def _handle_skill_defensive_stance(actor, target, dmg, details):
    """Xử lý kỹ năng Tư Thế Phòng Thủ của Chiến binh."""
    action, prefix, color, skill_level = details['action'], details['prefix'], details['color'], details['skill_level']
    duration = 3 + skill_level // 2 # Tăng thời gian hiệu lực mỗi 2 cấp

    # Áp dụng hiệu ứng tăng phòng thủ, khiêu khích và giảm tấn công
    # stat_mods giờ đã được định nghĩa trong data/status_effects_data.py cho 'defensive_stance'
    apply_status_effect(actor, 'defensive_stance', duration, owner=actor, actor_type=details['actor_type'])
    apply_status_effect(target, 'taunted', duration, owner=actor, actor_type=details['actor_type'], custom_data={'taunter': actor})
    apply_status_effect(actor, 'defensive_stance_cooldown', duration + 1, owner=actor, actor_type=details['actor_type']) # Thêm cooldown

    slow_print(f"{prefix} {color}{actor['name']} vào {action}, phòng thủ tăng vọt nhưng tấn công giảm sút, đồng thời khiêu khích {target['name']} trong {duration} lượt!{RESET}")

def _handle_skill_counter_stance(actor, target, dmg, details):
    """Xử lý kỹ năng Khiên Phản Công của Chiến binh."""
    action, prefix, color, skill_level = details['action'], details['prefix'], details['color'], details['skill_level']
    # Áp dụng hiệu ứng chờ phản đòn
    apply_status_effect(actor, 'counter_stance', 1, owner=actor, actor_type=details['actor_type'], custom_data={'power': 0.5 + skill_level * 0.1})
    slow_print(f"{prefix} {color}{actor['name']} vào thế {action}, sẵn sàng phản lại đòn tấn công tiếp theo!{RESET}")

def _handle_skill_lieu_mang(actor, target, dmg, details):
    """Xử lý kỹ năng Liều Mạng của Chiến binh, tạo Rage."""
    action, prefix, color = details['action'], details['prefix'], details['color']
    skill_data = SKILLS_DICT.get(action, {})
    
    final_dmg = int(dmg * skill_data.get('power', 1.6))
    target['hp'] = clamp(target['hp'] - final_dmg, 0, target['max_hp'])
    details['final_damage'] = final_dmg # Cập nhật sát thương cuối cùng để tính Nộ
    slow_print(f"{prefix} {color}{actor['name']} dùng {action}, gây {final_dmg} sát thương cho {target['name']}! ({target['hp']}/{target['max_hp']} HP){RESET}")
    # Hiệu ứng giảm phòng thủ và tạo Rage đã được xử lý tự động qua 'applies_effect' và 'generates'
    apply_status_effect(actor, 'self_def_down', 1, owner=actor, actor_type=details['actor_type'])