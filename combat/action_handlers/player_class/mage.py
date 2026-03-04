# d:\testSomething\combat\action_handlers\player_class\mage.py
from data.skills import SKILLS_DICT # Import để lấy thông tin skill
from combat.status_effects import apply_status_effect
from utils.display import slow_print, BRIGHT_MAGENTA, RESET, BRIGHT_YELLOW, BRIGHT_RED, BRIGHT_CYAN
import random
from utils.helper import clamp, roll_chance
from combat.combat_utils import _apply_skill_upgrades # Import hàm mới




def _handle_skill_bao_phep(actor, target, dmg, details):
    has_stormheart = any(item.get('legendary_effect') == 'stormheart' for item in actor.get('equipment', {}).values() if item)
    details['damage_type'] = SKILLS_DICT.get('Bão Phép', {}).get('element') # Thêm damage_type
    action, prefix, color, skill_level = details['action'], details['prefix'], details['color'], details['skill_level']
    
    slow_print(f"{prefix} {color}{actor['name']} tạo ra một cơn {action} hủy diệt!{RESET}")
    
    # --- TÍNH TOÁN SÁT THƯƠNG TỔNG HỢP ---
    class_stat_bonus = 1.0 + (actor.get('arcane_mastery', 1.0) - 1.0) * 0.7
    skill_power = SKILLS_DICT.get(action, {}).get('power', 1.2)
    level_bonus = (skill_level - 1) * 0.05
    base_skill_dmg = int(dmg * class_stat_bonus * skill_power * (1 + level_bonus))

    # Gây sát thương lên tất cả các mục tiêu
    all_targets = [target] + target.get('summons', [])
    for t in all_targets:
        t['hp'] = clamp(t['hp'] - base_skill_dmg, 0, t['max_hp'])
        slow_print(f"  -> {t['name']} nhận {base_skill_dmg} sát thương! ({t['hp']}/{t['max_hp']} HP){RESET}")

    if has_stormheart:
        slow_print(f"{BRIGHT_MAGENTA}[LEGENDARY] Trái Tim Bão Tố kéo tất cả kẻ địch vào và gây choáng!{RESET}")
        apply_status_effect(target, 'stun', 1, owner=actor, actor_type=details['actor_type'])
        for minion in target.get('summons', []):
            apply_status_effect(minion, 'stun', 1, owner=actor, actor_type=details['actor_type'])

def _handle_skill_fireball(actor, target, dmg, details):
    """Xử lý riêng cho Cầu Lửa để tích hợp Dòng Chảy Nguyên Tố."""
    prefix, color, skill_level = details['prefix'], details['color'], details['skill_level']
    skill_data = SKILLS_DICT.get('Cầu Lửa', {})
    details['damage_type'] = skill_data.get('element')

    # --- TÍNH TOÁN SÁT THƯƠNG TỔNG HỢP ---
    class_stat_bonus = 1.0 + (actor.get('arcane_mastery', 1.0) - 1.0) * 0.7
    skill_power = skill_data.get('power', 1.4)
    level_bonus = (skill_level - 1) * 0.05

    dmg_multiplier = class_stat_bonus * skill_power * (1 + level_bonus) # Bắt đầu với hệ số cơ bản

    # Xử lý cơ chế Dòng Chảy Nguyên Tố
    flow = actor.get('elemental_flow', {})
    if flow.get('element') == 'fire' and flow.get('stacks', 0) > 0:
        slow_print(f"   -> {BRIGHT_YELLOW}[Dòng Chảy] {actor['name']} giải phóng năng lượng Lửa, cường hóa đòn đánh!{RESET}")
        dmg_multiplier *= 1.5 # Tăng 50% sát thương từ Dòng Chảy
        actor['elemental_flow']['stacks'] = 0 # Tiêu thụ dòng chảy

    # --- SỬ DỤNG HÀM MỚI ĐỂ LẤY BONUS TỪ NÂNG CẤP ---
    initial_params = {
        'burn_chance': 0.1, # Tỉ lệ bỏng cơ bản
        'armor_melt_value': 0.0,
        'splash_damage_ratio': 0.0,
        'power_multiplier': dmg_multiplier # Truyền dmg_multiplier hiện tại để cộng dồn
    }
    upgraded_params = _apply_skill_upgrades(actor, 'Cầu Lửa', initial_params)
    
    burn_chance = upgraded_params['burn_chance']
    armor_melt_value = upgraded_params['armor_melt_value']
    splash_damage_ratio = upgraded_params['splash_damage_ratio']
    dmg_multiplier = upgraded_params['power_multiplier']

    # Xử lý nâng cấp "Lửa Lan" (cần xử lý riêng vì nó là add_effect)
    used_skill_obj = next((s for s in actor.get('skills', []) if isinstance(s, dict) and s.get('name') == 'Cầu Lửa'), None)
    fireball_spread_upgrade = next((up for up in used_skill_obj.get('upgrades', []) if up['id'] == 'fireball_spread'), None)
    if fireball_spread_upgrade and 'burn' in target.get('status', {}) and roll_chance(fireball_spread_upgrade['value']):
        other_targets = details.get('all_targets', [])
        for other_t in other_targets:
            if other_t != target and 'burn' not in other_t.get('status', {}):
                apply_status_effect(other_t, 'burn', 3, owner=actor, actor_type=details['actor_type'])
                slow_print(f"   -> {BRIGHT_RED}[CỘT MỐC] Lửa Lan: Hiệu ứng bỏng lan sang {other_t['name']}!{RESET}")


    final_dmg = int(dmg * dmg_multiplier)
    target['hp'] = clamp(target['hp'] - final_dmg, 0, target['max_hp'])
    
    if roll_chance(burn_chance):
        apply_status_effect(target, 'burn', 3, owner=actor, actor_type=details['actor_type']) # Áp dụng bỏng

        # Xử lý nâng cấp "Lửa Yếu Hóa"
        if armor_melt_value > 0 and 'burn' in target.get('status', {}):
            apply_status_effect(target, 'armor_shredded', 2, owner=actor, actor_type=details['actor_type'], custom_data={'value': armor_melt_value})
            slow_print(f"   -> {BRIGHT_RED}[CỘT MỐC] Lửa Yếu Hóa: Giáp của {target['name']} bị giảm!{RESET}")

    # Xử lý nâng cấp "Vụ Nổ Lớn"
    if splash_damage_ratio > 0:
        splash_dmg = int(final_dmg * splash_damage_ratio)
        for other_t in details.get('all_targets', []):
            if other_t != target:
                other_t['hp'] = clamp(other_t['hp'] - splash_dmg, 0, other_t['max_hp'])
                slow_print(f"   -> {BRIGHT_RED}[CỘT MỐC] Vụ Nổ Lớn: {other_t['name']} nhận {splash_dmg} sát thương lan!{RESET}")

    # Cập nhật stats_snapshot cho thử thách
    if 'stats_snapshot' not in actor: actor['stats_snapshot'] = {}
    actor['stats_snapshot']['enemies_burned'] = actor['stats_snapshot'].get('enemies_burned', 0) + 1 if 'burn' in target.get('status', {}) else 0

    slow_print(f"{prefix} {color}{actor['name']} tung Cầu Lửa, gây {final_dmg} sát thương và thiêu đốt {target['name']}!{RESET}")

def _handle_skill_bien_lua(actor, target, dmg, details):
    """Xử lý kỹ năng tiến hóa Biển Lửa."""
    action, prefix, color, skill_level = details['action'], details['prefix'], details['color'], details['skill_level']
    details['damage_type'] = SKILLS_DICT.get('Biển Lửa', {}).get('element')
    final_dmg = int(dmg * SKILLS_DICT.get('Biển Lửa', {}).get('power', 1.4) * (1 + skill_level * 0.05))
    target['hp'] = clamp(target['hp'] - final_dmg, 0, target['max_hp'])
    apply_status_effect(target, 'burn', 3, owner=actor, actor_type=details['actor_type']) # custom_data không cần thiết nữa
    slow_print(f"{prefix} {color}{actor['name']} tạo ra Biển Lửa, gây {final_dmg} sát thương và thiêu đốt {target['name']}!{RESET}")
    # Lan sang các mục tiêu phụ
    for minion in target.get('summons', []):
        if roll_chance(0.5): apply_status_effect(minion, 'burn', 3, owner=actor, actor_type=details['actor_type'])
        slow_print(f"   -> Lửa lan sang {minion['name']}!{RESET}")

def _handle_skill_energy_focus(actor, target, dmg, details):
    """Xử lý kỹ năng Tụ Năng Lượng."""
    action, prefix, color = details['action'], details['prefix'], details['color']
    
    # Logic AI đã được chuyển ra ngoài (vào player/ai.py).
    # Hàm này giờ chỉ nhận quyết định và thực thi.
    chosen_element = details.get('chosen_element_for_flow', 'arcane') # Mặc định là arcane nếu không có quyết định
    
    actor['elemental_flow'] = {'element': chosen_element, 'stacks': 1}
    slow_print(f"   -> {color}{actor['name']} vận {action}, tụ năng lượng nguyên tố {chosen_element.title()}!{RESET}")

def _handle_skill_dich_chuyen_tuc_thoi_mage(actor, target, dmg, details):
    """Xử lý kỹ năng Dịch Chuyển Tức Thời của Ảo Thuật Gia."""
    action, prefix, color = details['action'], details['prefix'], details['color']
    apply_status_effect(actor, 'evasion_boost', 1, owner=actor, actor_type=details['actor_type']) # evasion_boost đã có định nghĩa stat_mods
    slow_print(f"{prefix} {color}{actor['name']} dùng {action}, thân hình mờ ảo, tăng mạnh Né Tránh trong 1 lượt!{RESET}")

def _handle_skill_tia_eldritch(actor, target, dmg, details):
    """Xử lý kỹ năng cơ bản Tia Eldritch."""
    action, prefix, color, skill_level = details['action'], details['prefix'], details['color'], details['skill_level']
    skill_data = SKILLS_DICT.get(action, {})
    details['damage_type'] = skill_data.get('element') # Thêm damage_type
    # --- TÍNH TOÁN SÁT THƯƠNG TỔNG HỢP ---
    class_stat_bonus = 1.0 + (actor.get('arcane_mastery', 1.0) - 1.0) * 0.7
    skill_power = skill_data.get('power', 1.1)
    level_bonus = (skill_level - 1) * 0.05
    final_dmg = max(1, int(dmg * class_stat_bonus * skill_power * (1 + level_bonus)))
    target['hp'] = clamp(target['hp'] - final_dmg, 0, target['max_hp'])
    slow_print(f"{prefix} {BRIGHT_MAGENTA}{actor['name']} bắn ra một {action}, gây {final_dmg} sát thương bí ẩn! ({target['hp']}/{target['max_hp']} HP){RESET}")
    
def _handle_skill_frostbolt(actor, target, dmg, details):
    """Xử lý kỹ năng Băng Giá, tiêu thụ Dòng Chảy Băng."""
    prefix, color, skill_level = details['prefix'], details['color'], details['skill_level']
    skill_data = SKILLS_DICT.get('Băng Giá', {})

    # --- TÍNH TOÁN SÁT THƯƠNG TỔNG HỢP ---
    class_stat_bonus = 1.0 + (actor.get('arcane_mastery', 1.0) - 1.0) * 0.7
    skill_power = skill_data.get('power', 1.3)
    level_bonus = (skill_level - 1) * 0.05
    dmg_multiplier = class_stat_bonus * skill_power * (1 + level_bonus)

    # Xử lý cơ chế Dòng Chảy Nguyên Tố
    flow = actor.get('elemental_flow', {})
    if flow.get('element') == 'ice' and flow.get('stacks', 0) > 0:
        slow_print(f"   -> {BRIGHT_CYAN}[Dòng Chảy] {actor['name']} giải phóng năng lượng Băng, cường hóa cơn bão!{RESET}")
        dmg_multiplier *= (1 + flow.get('stacks', 0) * 0.25) # Mỗi stack tăng 25% sát thương
        actor['elemental_flow']['stacks'] = 0 # Tiêu thụ dòng chảy

    final_dmg = int(dmg * dmg_multiplier)
    target['hp'] = clamp(target['hp'] - final_dmg, 0, target['max_hp'])
    apply_status_effect(target, 'slowed', 2, owner=actor, actor_type=details['actor_type'])
    slow_print(f"{prefix} {color}{actor['name']} bắn một tia {details['action']}, gây {final_dmg} sát thương và làm chậm {target['name']}! ({target['hp']}/{target['max_hp']} HP){RESET}")

def _handle_skill_eldritch_fury(actor, target, dmg, details):
    """
    Xử lý kỹ năng Eldritch Cơn Thịnh Nộ.
    Sát thương được khuếch đại dựa trên lượng mana đã mất của Pháp sư.
    """
    action, prefix, color, skill_level = details['action'], details['prefix'], details['color'], details['skill_level']
    
    mana_missing = actor.get('max_mana', 0) - actor.get('mana', 0)
    
    # Hệ số nhân sát thương: mỗi 10 mana đã mất tăng 1% sát thương
    damage_multiplier = 1.0 + (mana_missing / 10) * 0.01
    
    # --- TÍNH TOÁN SÁT THƯƠNG TỔNG HỢP ---
    class_stat_bonus = 1.0 + (actor.get('arcane_mastery', 1.0) - 1.0) * 0.7
    final_dmg = int(dmg * class_stat_bonus * damage_multiplier)

    slow_print(f"{prefix} {BRIGHT_MAGENTA}{actor['name']} giải phóng {action}, biến sự cạn kiệt mana thành sức mạnh hủy diệt!{RESET}")
    slow_print(f"   -> {BRIGHT_YELLOW}Năng lượng đã mất cường hóa đòn đánh, gây {final_dmg} sát thương Hỗn mang!{RESET}")
    target['hp'] = clamp(target['hp'] - final_dmg, 0, target['max_hp'])
