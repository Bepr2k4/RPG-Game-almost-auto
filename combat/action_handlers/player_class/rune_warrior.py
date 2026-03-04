# d:\testSomething\combat\action_handlers\player_class\rune_warrior.py
from combat.status_effects import apply_status_effect
from utils.display import slow_print, BRIGHT_MAGENTA, RESET
from utils.helper import clamp, roll_chance
from combat.combat_utils import _apply_skill_upgrades # Import hàm mới
from data.skills import SKILLS_DICT

def _handle_skill_giai_phong_co_ngu(actor, target, dmg, details):
    has_rune_echo = any(item.get('legendary_effect') == 'rune_echo' for item in actor.get('equipment', {}).values() if item)
    action, prefix, color, skill_level = details['action'], details['prefix'], details['color'], details['skill_level']
    charges = actor.get('rune_points', 0) # Đọc từ tài nguyên chính

    if charges > 0:
        if not (has_rune_echo and roll_chance(0.25)): # Xử lý hiệu ứng Legendary
            actor['rune_points'] = 0 # Tiêu thụ hết điểm
        else: slow_print(f"   -> {BRIGHT_MAGENTA}[LEGENDARY] Vọng Âm Cổ Ngữ vang lên, không tiêu tốn năng lượng!{RESET}")

        # --- Tích hợp rune_attunement ---
        rune_attunement_bonus = actor.get('rune_attunement', 1.0)
        bonus_dmg_per_charge = actor.get('base_attack', 10) * 0.8

        # --- SỬ DỤNG HÀM MỚI ĐỂ LẤY BONUS TỪ NÂNG CẤP ---
        initial_params = {
            'bonus_dmg_per_charge': bonus_dmg_per_charge,
            'armor_shred_chance': 0.0
        }
        upgraded_params = _apply_skill_upgrades(actor, action, initial_params)
        
        bonus_dmg_per_charge = upgraded_params['bonus_dmg_per_charge']
        armor_shred_chance = upgraded_params['armor_shred_chance']

        # --- TÍNH TOÁN SÁT THƯƠNG TỔNG HỢP ---
        class_stat_bonus = 1.0 + (actor.get('rune_attunement', 1.0) - 1.0) * 0.55
        skill_power = SKILLS_DICT.get(action, {}).get('power', 1.2)
        level_bonus = (skill_level - 1) * 0.05

        # Tính sát thương cơ bản của kỹ năng
        skill_base_dmg = int(dmg * class_stat_bonus * skill_power * (1 + level_bonus))
        # Tính sát thương cộng thêm từ Cổ Ngữ
        bonus_damage_from_runes = charges * bonus_dmg_per_charge * rune_attunement_bonus
        final_dmg = skill_base_dmg + int(bonus_damage_from_runes)
        
        if charges >= 5:
            final_dmg = int(final_dmg * 1.2) # Bonus mặc định khi đủ 5 điểm
            if roll_chance(armor_shred_chance):
                apply_status_effect(target, 'armor_shredded', 3, owner=actor, actor_type=details['actor_type']) # custom_data không cần thiết nữa
                slow_print(f"   -> {BRIGHT_RED}[CỘT MỐC] Đòn đánh hủy diệt làm tan vỡ giáp của {target['name']}!{RESET}")

        target['hp'] = clamp(target['hp'] - final_dmg, 0, target['max_hp'])
        slow_print(f"{prefix} {color}{actor['name']} {action} với {charges} điểm Cổ Ngữ, gây {final_dmg} sát thương bùng nổ!{RESET}")
    else:
        slow_print(f"{prefix} {color}{actor['name']} cố gắng {action} nhưng không có năng lượng!{RESET}")

def _handle_skill_co_ngu_hap_thu(actor, target, dmg, details):
    action, prefix, color = details['action'], details['prefix'], details['color']
    charges = actor.get('rune_points', 0)
    if charges > 0:
        shield_amount = int(charges * (actor['defense'] + actor['level'] * 2) * actor.get('rune_charge_speed', 1.0))
        actor['rune_points'] = 0 # Tiêu thụ Cổ Ngữ
        apply_status_effect(actor, 'damage_shield', 99, owner=actor, actor_type=details['actor_type'], custom_data={'amount': shield_amount})
        slow_print(f"{prefix} {color}{actor['name']} tiêu thụ {charges} Cổ Ngữ tạo ra một tấm khiên hấp thụ {shield_amount} sát thương!{RESET}")
    else:
        slow_print(f"{prefix} {color}{actor['name']} cố gắng hấp thụ nhưng không có Cổ Ngữ.{RESET}")

def _handle_skill_cuong_hoa_co_ngu(actor, target, dmg, details):
    """Xử lý kỹ năng Cường Hóa Cổ Ngữ."""
    action, prefix, color = details['action'], details['prefix'], details['color']
    # Nhận ngay 2 điểm Cổ Ngữ
    current_points = actor.get('rune_points', 0)
    new_points = min(current_points + 2, 5) # Giới hạn tối đa 5 điểm
    actor['rune_points'] = new_points
    apply_status_effect(actor, 'weakened', 2, owner=actor, actor_type=details['actor_type']) # Không cần custom_data
    
    slow_print(f"{prefix} {color}{actor['name']} tập trung, nhận ngay 2 Cổ Ngữ nhưng phòng thủ giảm sút! (Tổng: {new_points}){RESET}")

def _handle_skill_co_ngu_ho_the(actor, target, dmg, details):
    """Xử lý kỹ năng Cổ Ngữ Hộ Thể (tạo orb shield)."""
    action, prefix, color, skill_level = details['action'], details['prefix'], details['color'], details['skill_level']
    charges = actor.get('rune_points', 0)
    if charges > 0:
        shield_amount = int(charges * (actor['defense'] + actor['level'] * 3) * actor.get('rune_attunement', 1.0))
        actor['rune_points'] = 0 # Tiêu thụ Cổ Ngữ
        apply_status_effect(actor, 'damage_shield', 3, owner=actor, actor_type=details['actor_type'], custom_data={'amount': shield_amount, 'reflection': 0.2}) # Thêm hiệu ứng phản sát thương
        slow_print(f"{prefix} {color}{actor['name']} tiêu thụ {charges} Cổ Ngữ, tạo ra một Cổ Ngữ Hộ Thể hấp thụ {shield_amount} sát thương và phản lại 20% sát thương nhận vào!{RESET}")
    else:
        slow_print(f"{prefix} {color}{actor['name']} cố gắng tạo hộ thể nhưng không có Cổ Ngữ.{RESET}")

def _handle_skill_bung_no_co_ngu(actor, target, dmg, details):
    """Xử lý kỹ năng Bùng Nổ Cổ Ngữ."""
    action, prefix, color = details['action'], details['prefix'], details['color']
    charges = actor.get('rune_points', 0) # Đọc từ tài nguyên chính
    if charges > 0:
        actor['rune_points'] = 0 # Tiêu thụ Cổ Ngữ ngay

        # --- TÍNH TOÁN SÁT THƯƠNG TỔNG HỢP ---
        class_stat_bonus = 1.0 + (actor.get('rune_attunement', 1.0) - 1.0) * 0.55
        skill_power = SKILLS_DICT.get(action, {}).get('power', 0.8)
        level_bonus = (details['skill_level'] - 1) * 0.05
        # --- CẢI TIẾN: Tích hợp Rune Attunement ---
        rune_attunement_bonus = actor.get('rune_attunement', 1.0)
        bonus_per_charge = actor.get('base_attack', 10) * 0.4 # Giảm nhẹ power gốc để cân bằng

        skill_base_dmg = int(dmg * class_stat_bonus * skill_power * (1 + level_bonus))
        final_dmg_per_target = skill_base_dmg + int(charges * bonus_per_charge * rune_attunement_bonus)

        slow_print(f"{prefix} {BRIGHT_MAGENTA}{actor['name']} cho {action} với {charges} điểm Cổ Ngữ, gây sát thương lên tất cả kẻ địch!{RESET}")
        # Gây sát thương lan cho các mục tiêu phụ
        all_targets = [target] + details.get('all_targets', [])
        for t in all_targets:
            t['hp'] = clamp(t['hp'] - final_dmg_per_target, 0, t['max_hp'])
            slow_print(f"   -> {t['name']} nhận {final_dmg_per_target} sát thương! ({t['hp']}/{t['max_hp']} HP){RESET}")
    else:
        slow_print(f"{prefix} {color}{actor['name']} cố gắng bùng nổ nhưng không có năng lượng Cổ Ngữ!{RESET}")

def _handle_skill_toc_chien(actor, target, dmg, details):
    """Xử lý kỹ năng Tốc Chiến cho Chiến Binh Cổ Ngữ, tạo ra Cổ Ngữ."""
    action, prefix, color = details['action'], details['prefix'], details['color']
    skill_data = SKILLS_DICT.get(action, {})
    
    # Gây sát thương
    final_dmg = int(dmg * skill_data.get('power', 1.2))
    target['hp'] = clamp(target['hp'] - final_dmg, 0, target['max_hp'])
    slow_print(f"{prefix} {color}{actor['name']} dùng {action}, gây {final_dmg} sát thương cho {target['name']}! ({target['hp']}/{target['max_hp']} HP){RESET}")

    # SỬA LỖI: Chỉ tạo Cổ Ngữ nếu người dùng là Chiến Binh Cổ Ngữ
    if 'Chiến Binh Cổ Ngữ' in actor.get('class', ''):
        from combat.combat_utils import gain_resource # Import cục bộ
        gain_resource(actor, 'rune_points', 1)
