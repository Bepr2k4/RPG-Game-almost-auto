from utils.display import slow_print, BRIGHT_YELLOW, RESET, BRIGHT_RED
from utils.helper import clamp
from data.skills import SKILLS_DICT
from combat.status_effects import apply_status_effect

def _handle_skill_piercing_shot(actor, target, dmg, details):
    # note: Xử lý kỹ năng "Tên Xuyên Phá", gây sát thương đơn mục tiêu và tiêu thụ điểm Tập Trung để khuếch đại sát thương.
    action, prefix, color = details['action'], details['prefix'], details['color']
    skill_data = SKILLS_DICT.get(action, {})
    
    focus_points = actor.get('focus_points', 0)
    bonus_per_point = skill_data.get('consumes', {}).get('per_point_bonus', 0.15)
    
    damage_multiplier = 1.0
    if focus_points > 0:
        damage_multiplier += focus_points * bonus_per_point
        slow_print(f"   -> {BRIGHT_YELLOW}{actor['name']} tiêu thụ {focus_points} điểm Tập Trung, khuếch đại sát thương!{RESET}")
        actor['focus_points'] = 0 # logic: Tiêu thụ tất cả điểm Tập Trung hiện có.
        details['resource_spender_used'] = True # logic: Đánh dấu rằng một kỹ năng xả tài nguyên đã được sử dụng.

    final_dmg = int(dmg * skill_data.get('power', 1.8) * damage_multiplier)
    target['hp'] = clamp(target['hp'] - final_dmg, 0, target['max_hp'])
    details['final_damage'] = final_dmg
    slow_print(f"{prefix} {color}{actor['name']} bắn một {action}, gây {final_dmg} sát thương cho {target['name']}! ({target['hp']}/{target['max_hp']} HP){RESET}")

def _handle_skill_arrow_rain(actor, target, dmg, details):
    # note: Xử lý kỹ năng "Mưa Tên", gây sát thương diện rộng và tiêu thụ điểm Tập Trung để tăng cường hiệu quả.
    action, prefix, color = details['action'], details['prefix'], details['color']
    skill_data = SKILLS_DICT.get(action, {})
    
    focus_points = actor.get('focus_points', 0)
    bonus_per_point = skill_data.get('consumes', {}).get('per_point_bonus', 0.15)
    
    damage_multiplier = 1.0
    if focus_points > 0:
        damage_multiplier += focus_points * bonus_per_point
        slow_print(f"   -> {BRIGHT_YELLOW}{actor['name']} tiêu thụ {focus_points} điểm Tập Trung, cường hóa Mưa Tên!{RESET}")
        actor['focus_points'] = 0 # logic: Tiêu thụ tất cả điểm Tập Trung hiện có.
        details['resource_spender_used'] = True # logic: Đánh dấu rằng một kỹ năng xả tài nguyên đã được sử dụng.

    final_dmg = int(dmg * skill_data.get('power', 0.8) * damage_multiplier)
    
    # logic: Gây sát thương lên mục tiêu chính.
    target['hp'] = clamp(target['hp'] - final_dmg, 0, target['max_hp'])
    details['final_damage'] = final_dmg
    slow_print(f"{prefix} {color}{actor['name']} tung ra {action}, gây {final_dmg} sát thương cho {target['name']}!{RESET}")
    
    # logic: Gây sát thương tương tự lên các mục tiêu phụ trong phạm vi (nếu có).
    for secondary_target in details.get('all_targets', []):
        secondary_target['hp'] = clamp(secondary_target['hp'] - final_dmg, 0, secondary_target['max_hp'])
        slow_print(f"   -> {BRIGHT_RED}Mưa tên cũng gây {final_dmg} sát thương cho {secondary_target['name']}!{RESET}")

def _handle_skill_marked_shot(actor, target, dmg, details):
    # note: Xử lý kỹ năng "Mũi Tên Đánh Dấu", một kỹ năng tạo điểm Tập Trung và áp dụng hiệu ứng đánh dấu.
    # logic: Việc tạo điểm Tập Trung và áp dụng hiệu ứng đã được xử lý tự động bởi hệ thống skill.
    # logic: Hàm này chủ yếu dùng để in thông báo xác nhận.
    slow_print(f"{details['prefix']} {details['color']}{actor['name']} bắn Mũi Tên Đánh Dấu, làm lộ điểm yếu của {target['name']}!{RESET}")

def _handle_skill_wind_arrow(actor, target, dmg, details):
    # note: Xử lý kỹ năng "Mũi Tên Gió", gây sát thương và áp dụng hiệu ứng làm chậm lên mục tiêu.
    action, prefix, color = details['action'], details['prefix'], details['color']
    skill_data = SKILLS_DICT.get(action, {})

    final_dmg = int(dmg * skill_data.get('power', 1.5))
    target['hp'] = clamp(target['hp'] - final_dmg, 0, target['max_hp'])
    details['final_damage'] = final_dmg

    # logic: Áp dụng hiệu ứng làm chậm ('slowed') trong 2 lượt.
    apply_status_effect(target, 'slowed', 2, owner=actor, actor_type=details['actor_type'])
    slow_print(f"{prefix} {color}{actor['name']} bắn một {action}, gây {final_dmg} sát thương và làm chậm {target['name']}! ({target['hp']}/{target['max_hp']} HP){RESET}")