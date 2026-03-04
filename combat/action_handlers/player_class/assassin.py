from combat.combat_utils import _generic_skill_handler
from utils.display import slow_print, RESET, BRIGHT_CYAN, BRIGHT_RED, BRIGHT_GREEN, BRIGHT_YELLOW
from data.skills import SKILLS_DICT
from utils.helper import clamp, roll_chance
from combat.status_effects import apply_status_effect
from combat.combat_utils import _apply_skill_upgrades


def _handle_skill_an_than(actor, target, dmg, details):
    # note: Xử lý kỹ năng "Ẩn Thân", cho phép Sát Thủ vào trạng thái tàng hình và tạo điểm combo.
    action, prefix, color = details['action'], details['prefix'], details['color']
    # logic: Hiệu ứng 'stealth' và việc tạo điểm combo được xử lý tự động thông qua 'applies_effect' và 'generates' trong SKILLS_DICT.
    # logic: Hàm này chủ yếu dùng để in thông báo xác nhận.
    slow_print(f"{prefix} {color}{actor['name']} hòa mình vào bóng tối, trở nên vô hình!{RESET}")

def _handle_skill_bong_ma_hut_mau(actor, target, dmg, details):
    # note: Xử lý kỹ năng "Bóng Ma Hút Máu", một đòn tấn công từ tàng hình gây sát thương và hút máu dựa trên điểm combo.
    action, prefix, color = details['action'], details['prefix'], details['color']
    skill_data = SKILLS_DICT.get(action, {})

    if 'stealth' not in actor.get('status', {}):
        slow_print(f"{prefix} {color}{actor['name']} cố gắng dùng {action} nhưng không ở trong trạng thái Tàng Hình!{RESET}", 0.02)
        return

    combo_points = actor.get('combo_points', 0)
    if combo_points == 0:
        slow_print(f"{prefix} {color}{actor['name']} cố gắng dùng {action} nhưng không có Điểm Combo!{RESET}", 0.02)
        return

    # logic: AI quyết định số điểm combo tối đa có thể tiêu thụ (ví dụ: 3 điểm).
    points_to_consume = min(combo_points, 3)
    actor['combo_points'] -= points_to_consume

    slow_print(f"{prefix} {BRIGHT_RED}{actor['name']} trườn ra từ bóng tối, tiêu thụ {points_to_consume} Điểm Combo!{RESET}", 0.02)

    # logic: Áp dụng các hiệu ứng khác nhau tùy thuộc vào số điểm combo tiêu thụ.
    final_dmg = int(dmg * skill_data.get('power', 2.0))
    lifesteal_ratio = 0.0
    temp_details = details.copy()

    # logic: Kỹ năng tận dụng buff "Điểm Yếu Lộ Rõ" để đảm bảo đòn đánh chí mạng.
    if 'weak_point_exposed' in actor.get('status', {}):
        slow_print(f"   -> {BRIGHT_YELLOW}[ĐIỂM YẾU LỘ RÕ] {actor['name']} tung đòn chí mạng!{RESET}", 0.02)
        temp_details['crit_hit'] = True

    # logic: Hiệu ứng cộng dồn dựa trên số điểm combo đã tiêu thụ.
    if points_to_consume >= 1:
        lifesteal_ratio += skill_data['combo_point_effects']['1']['lifesteal_ratio']
    if points_to_consume >= 2:
        final_dmg = int(final_dmg * skill_data['combo_point_effects']['2']['damage_multiplier'])
        slow_print(f"   -> {BRIGHT_YELLOW}Đòn đánh được cường hóa!{RESET}", 0.02)
    if points_to_consume >= 3:
        # logic: Thêm bonus xuyên giáp 100% cho đòn đánh.
        temp_details['temp_bonuses'] = {'armor_penetration_bonus': 1.0}
        slow_print(f"   -> {BRIGHT_RED}Đòn đánh xuyên thấu mọi lớp giáp!{RESET}", 0.02)
        # logic: Gây hiệu ứng chảy máu cho mục tiêu.
        apply_status_effect(target, 'bleeding', 3, owner=actor, actor_type=details['actor_type'])
        slow_print(f"   -> {BRIGHT_RED}Mục tiêu bị chảy máu sâu!{RESET}", 0.02)

    # logic: Tính toán lại sát thương với các bonus (nếu có).
    from combat.action_handler import execute_action
    # note: Sát thương được tính toán lại một cách đơn giản ở đây, có thể cần một hàm tính sát thương chung trong tương lai.
    armor_pen = actor.get('armor_penetration', 0) + temp_details.get('temp_bonuses', {}).get('armor_penetration_bonus', 0)
    target_defense_after_pen = target.get('defense', 0) * (1 - clamp(armor_pen, 0, 1))
    final_dmg = max(1, int(actor.get('attack', 10) * skill_data.get('power', 2.0) * 50 / (50 + target_defense_after_pen)))

    target['hp'] = clamp(target['hp'] - final_dmg, 0, target['max_hp'])
    slow_print(f"{prefix} {BRIGHT_RED}{actor['name']} bất ngờ tấn công, gây {final_dmg} sát thương!{RESET}", 0.02)

    if lifesteal_ratio > 0:
        lifesteal_amount = int(final_dmg * lifesteal_ratio)
        actor['hp'] = clamp(actor['hp'] + lifesteal_amount, 0, actor['max_hp'])
        slow_print(f"   -> {BRIGHT_GREEN}Hút {lifesteal_amount} sinh lực từ mục tiêu!{RESET}", 0.02)

    if 'stealth' in actor['status']:
        del actor['status']['stealth'] # logic: Sát Thủ hiện hình sau khi tấn công.

def _handle_skill_dich_chuyen_sat_na(actor, target, dmg, details):
    # note: Xử lý kỹ năng "Dịch Chuyển Sát Na", tăng cường khả năng né tránh tạm thời cho Sát Thủ.
    action, prefix, color = details['action'], details['prefix'], details['color']
    skill_data = SKILLS_DICT.get(action, {})
    evasion_boost_value = skill_data.get('evasion_boost', 0.8)
    duration = skill_data.get('duration', 1)
    apply_status_effect(actor, 'evasion_boost', duration, owner=actor, actor_type=details['actor_type'])
    slow_print(f"{prefix} {color}{actor['name']} dùng {action}, trở nên gần như không thể bị tấn công trong giây lát!{RESET}")

def _handle_skill_doat_menh(actor, target, dmg, details):
    # note: Xử lý kỹ năng "Đoạt Mệnh", gây sát thương và có khả năng kết liễu mục tiêu ở ngưỡng HP thấp, đồng thời hút máu.
    action, prefix, color, skill_level = details['action'], details['prefix'], details['color'], details['skill_level']
    
    # logic: Áp dụng các nâng cấp cột mốc kỹ năng.
    initial_params = {
        'execute_threshold': 0.4,
        'lifesteal_ratio': 0.0
    }
    upgraded_params = _apply_skill_upgrades(actor, action, initial_params)
    
    execute_threshold = upgraded_params['execute_threshold']
    lifesteal_ratio = upgraded_params['lifesteal_ratio']
    
    final_dmg = int(dmg * 1.8)

    if target['hp'] / target['max_hp'] < execute_threshold:
        final_dmg = int(final_dmg * 1.5) # logic: Tăng 50% sát thương nếu mục tiêu dưới ngưỡng kết liễu.
        slow_print(f"{prefix} {BRIGHT_RED}{actor['name']} tung đòn kết liễu!{RESET}")
        target['hp'] = clamp(target['hp'] - final_dmg, 0, target['max_hp'])
        if lifesteal_ratio > 0 and target['hp'] == 0:
            heal_amount = int(actor['max_hp'] * lifesteal_ratio)
            actor['hp'] = clamp(actor['hp'] + heal_amount, 0, actor['max_hp'])
            slow_print(f"   -> {BRIGHT_GREEN}Hút {heal_amount} sinh lực từ mục tiêu đã bị kết liễu!{RESET}")
    else:
        target['hp'] = clamp(target['hp'] - final_dmg, 0, target['max_hp'])
    slow_print(f"{prefix} {color}{actor['name']} dùng {action}, gây {final_dmg} sát thương cho {target['name']}! ({target['hp']}/{target['max_hp']} HP){RESET}")

def _handle_skill_am_sat(actor, target, dmg, details):
    # note: Xử lý kỹ năng "Ám Sát", một kỹ năng gây sát thương chí mạng cao.
    action, prefix, color, skill_level = details['action'], details['prefix'], details['color'], details['skill_level']
    skill_data = SKILLS_DICT.get(action, {})
    
    # logic: Ám Sát luôn đảm bảo chí mạng.
    details['crit_hit'] = True
    
    final_dmg = int(dmg * skill_data.get('power', 2.5))
    _generic_skill_handler(actor, target, final_dmg, details)
    slow_print(f"{prefix} {BRIGHT_RED}{actor['name']} thực hiện {action} tàn khốc, gây {final_dmg} sát thương chí mạng!{RESET}")

def _handle_skill_lien_hoan_kich(actor, target, dmg, details):
    # note: Xử lý kỹ năng "Liên Hoàn Kích", một kỹ năng tạo điểm combo và gây sát thương.
    action, prefix, color = details['action'], details['prefix'], details['color']
    # logic: Logic tạo Điểm Combo đã được xử lý bởi cơ chế 'generates' chung trong action_handler.py để tránh tính điểm hai lần.
    # logic: Hàm này chủ yếu gây sát thương và xử lý các hiệu ứng phụ.
    
    skill_power = SKILLS_DICT.get(action, {}).get('power', 1.0)
    final_dmg = max(1, int(dmg * skill_power))

    # logic: Kiểm tra và tận dụng buff "Điểm Yếu Lộ Rõ" để đảm bảo đòn đánh chí mạng.
    if 'weak_point_exposed' in actor.get('status', {}):
        slow_print(f"   -> {BRIGHT_YELLOW}[ĐIỂM YẾU LỘ RÕ] {actor['name']} tung đòn chí mạng!{RESET}")
        crit_multiplier = actor.get('crit_damage', 1.5)
        final_dmg = int(final_dmg * crit_multiplier)
        details['crit_hit'] = True # logic: Đánh dấu là đòn chí mạng để kích hoạt các hiệu ứng khác (ví dụ: "Nắm Bắt Thời Cơ").

    target['hp'] = clamp(target['hp'] - final_dmg, 0, target['max_hp'])
    slow_print(f"{prefix} {color}{actor['name']} dùng {action}, gây {final_dmg} sát thương cho {target['name']}! ({target['hp']}/{target['max_hp']} HP){RESET}")

    # logic: Bất kỳ đòn tấn công nào không được thiết kế đặc biệt để duy trì tàng hình sẽ phá vỡ nó.
    if 'stealth' in actor.get('status', {}):
        # logic: Nếu kỹ năng đang dùng không thuộc danh sách các kỹ năng tàng hình của Sát Thủ, sẽ hiện diện.
        del actor['status']['stealth']
        slow_print(f"   -> {BRIGHT_YELLOW}Hành động tấn công đã làm {actor['name']} lộ diện!{RESET}")

def _handle_skill_ket_lieu(actor, target, dmg, details):
    # note: Xử lý kỹ năng "Kết Liễu", một kỹ năng chí mạng tiêu thụ điểm combo để khuếch đại sát thương.
    action, prefix, color = details['action'], details['prefix'], details['color']
    skill_data = SKILLS_DICT.get(action, {})

    # logic: Kỹ năng này được đảm bảo chí mạng và sát thương chí mạng cơ bản đã được tính toán trong action_handler.
    # logic: Ở đây, chỉ tính toán phần khuếch đại sát thương từ Điểm Combo.
    combo_points = actor.get('combo_points', 0)

    # logic: Kỹ năng có thể được tăng cường nếu mục tiêu đang chịu hiệu ứng "Điểm Yếu Lộ Rõ".
    if 'weak_point_exposed' in actor.get('status', {}):
        slow_print(f"   -> {BRIGHT_YELLOW}[ĐIỂM YẾU LỘ RÕ] {actor['name']} tung đòn kết liễu hiểm hóc hơn!{RESET}")
        # note: Có thể thêm bonus sát thương chí mạng tại đây.

    details['crit_hit'] = True # logic: Đảm bảo đây là đòn chí mạng để kích hoạt các hiệu ứng khác.
    if combo_points > 0:
        bonus_crit_multiplier = combo_points * skill_data['consumes']['per_point_bonus']
        # logic: Sát thương cơ bản (bao gồm chí mạng mặc định) đã được tính, giờ chỉ nhân thêm bonus từ combo.
        final_dmg = int(dmg * (1 + bonus_crit_multiplier))

        actor['combo_points'] = 0 # logic: Tiêu thụ tất cả Điểm Combo.

        target['hp'] = clamp(target['hp'] - final_dmg, 0, target['max_hp'])
        slow_print(f"{prefix} {BRIGHT_RED}{actor['name']} tung đòn {action} với {combo_points} Điểm Combo, gây {final_dmg} sát thương chí mạng!{RESET}")

        # logic: Các hiệu ứng phụ dựa trên số điểm combo tiêu thụ.
        if combo_points >= 5 and (target['hp'] - final_dmg <= 0):
            actor['combo_points'] = 1 # logic: Hoàn lại 1 điểm combo nếu kết liễu mục tiêu.
            slow_print(f"   -> {BRIGHT_YELLOW}Đòn kết liễu hoàn hảo, hoàn lại 1 Điểm Combo!{RESET}")
        elif combo_points >= 3:
            apply_status_effect(target, 'bleeding', 3, owner=actor, actor_type=details['actor_type'])
            slow_print(f"   -> {BRIGHT_RED}Mục tiêu bị chảy máu sâu!{RESET}")

    else:
        slow_print(f"{prefix} {color}{actor['name']} cố gắng {action} nhưng không có Điểm Combo!{RESET}")
        # logic: Gây sát thương cơ bản nếu không có điểm combo thay vì không làm gì cả.
        target['hp'] = clamp(target['hp'] - dmg, 0, target['max_hp'])
        slow_print(f"{prefix} {color}{actor['name']} tung một đòn đánh thường, gây {dmg} sát thương.{RESET}")
