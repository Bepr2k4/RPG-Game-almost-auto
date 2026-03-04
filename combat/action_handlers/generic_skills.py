from combat.status_effects import apply_status_effect
from utils.display import slow_print, BRIGHT_CYAN, RESET, BRIGHT_YELLOW, BRIGHT_RED
from data.skills import SKILLS_DICT
from utils.helper import roll_chance

def _handle_skill_buff(actor, target, dmg, details):
    # note: Xử lý các kỹ năng buff chung, áp dụng hiệu ứng tích cực lên người thi triển hoặc mục tiêu.
    skill_name, prefix, color = details['action'], details['prefix'], details['color']
    skill_data = SKILLS_DICT.get(skill_name, {})
    # logic: Ưu tiên lấy tên hiệu ứng từ trường 'effect', nếu không có thì từ 'applies_effect'.
    effect_name = skill_data.get('effect') or skill_data.get('applies_effect', {}).get('name')

    duration = skill_data.get('duration', 3) # logic: Thời gian hiệu lực mặc định của buff là 3 lượt.
    effect_desc = skill_data.get('effect_desc', 'một hiệu ứng đặc biệt') # logic: Mô tả hiệu ứng cho thông báo.

    if effect_name:
        apply_status_effect(actor, effect_name, duration, owner=actor, actor_type=details['actor_type'])
        slow_print(f"{prefix} {color}{actor['name']} dùng {skill_name}, nhận {effect_desc} trong {duration} lượt!{RESET}")

        # logic: Áp dụng cooldown riêng cho một số kỹ năng cụ thể.
        if skill_name == 'Khiên Ánh Sáng':
            apply_status_effect(actor, 'light_shield_cooldown', duration + 1, owner=actor, actor_type=details['actor_type'])

        # logic: Cập nhật chỉ số thống kê 'times_shielded' cho các thử thách.
        if 'stats_snapshot' not in actor: actor['stats_snapshot'] = {}
        actor['stats_snapshot']['times_shielded'] = actor['stats_snapshot'].get('times_shielded', 0) + 1

    else:
        slow_print(f"{prefix} {BRIGHT_YELLOW}Lỗi: Kỹ năng buff '{skill_name}' không có hiệu ứng được xử lý!{RESET}")

def _handle_skill_debuff(actor, target, dmg, details):
    """Handles generic debuff skills like Nguyền Rủa Chảy Máu."""
    action, prefix, color = details['action'], details['prefix'], details['color']
    skill_data = SKILLS_DICT.get(action, {})
    effect = skill_data.get('effect')
    
    # Hiệu ứng đã được xử lý bởi action_handler thông qua 'applies_effect' trong skill_data
    # Hàm này chỉ cần hiển thị thông báo chung hoặc thông báo tùy chỉnh nếu cần
    slow_print(f"{prefix} {color}{actor['name']} dùng {action}, áp dụng hiệu ứng bất lợi lên {target['name']}!{RESET}")

    # --- Xử lý hiệu ứng bị động đặc biệt: Cổ Ngữ Huyết Thệ ---
    # Kiểm tra xem người dùng có kỹ năng bị động "Cổ Ngữ Huyết Thệ" không
    has_runic_detonation = any(s.get('effect') == 'runic_detonation' for s in actor.get('skills', []))

    # Nếu kỹ năng đang dùng có tiêu thụ 'rune_points'
    if has_runic_detonation and skill_data.get('consumes', {}).get('resource') == 'rune_points':
        consumed_points = actor.get('rune_points', 0) # Giả sử điểm đã được tiêu thụ trước đó và reset
        if consumed_points > 0:
            # --- CẢI TIẾN: Tích hợp Rune Attunement ---
            rune_attunement_bonus = actor.get('rune_attunement', 1.0)
            detonation_dmg = int(consumed_points * 15 * rune_attunement_bonus) # Ví dụ: 15 sát thương mỗi điểm, nhân với Đồng điệu
            target['hp'] -= detonation_dmg
            slow_print(f"{prefix} {BRIGHT_CYAN}[Cổ Ngữ Huyết Thệ] một vụ nổ nhỏ gây thêm {detonation_dmg} sát thương!{RESET}")