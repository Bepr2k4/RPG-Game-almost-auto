from combat.status_effects import apply_status_effect
from utils.display import slow_print, BRIGHT_MAGENTA, RESET, BRIGHT_YELLOW, BRIGHT_RED, BRIGHT_CYAN
from utils.helper import clamp, roll_chance

def _display_combo_banner(combo_name):
    # note: Hiển thị một banner lớn trên màn hình để thông báo combo đã được kích hoạt thành công.
    title = f"💥 C-C-C-COMBO BREAKER: {combo_name.upper()} 💥"
    line = "✨" * (len(title) // 2)
    slow_print(f"\n{BRIGHT_YELLOW}{line}{RESET}")
    slow_print(f"{BRIGHT_MAGENTA}{title}{RESET}")
    slow_print(f"{BRIGHT_YELLOW}{line}{RESET}\n")

def _handle_combo_thermal_shock(actor, target, combo_data, details):
    # note: Xử lý combo "Sốc Nhiệt", tăng cường sát thương và tỉ lệ gây choáng cho đòn đánh kích hoạt.
    _display_combo_banner(combo_data['name'])
    slow_print(f"{BRIGHT_MAGENTA}{combo_data['description']}{RESET}")

    # logic: Tăng cường kỹ năng kích hoạt bằng cách thêm bonus sát thương và tỉ lệ choáng.
    params = combo_data['params']
    details['damage_multiplier_bonus'] = params.get('damage_multiplier', 1.0) - 1.0
    details['stun_chance_bonus'] = params.get('stun_chance', 0.0)
    slow_print(f"  -> {BRIGHT_YELLOW}Đòn đánh tiếp theo được cường hóa bởi Sốc Nhiệt!{RESET}")

def _handle_combo_lethal_injection(actor, target, combo_data, details):
    # note: Xử lý combo "Mũi Tiêm Chết Người", kích hoạt sát thương độc tức thì và kéo dài hiệu ứng độc.
    _display_combo_banner(combo_data['name'])
    slow_print(f"{BRIGHT_MAGENTA}{combo_data['description']}{RESET}")

    params = combo_data['params']
    # logic: Kích hoạt một phần sát thương độc ngay lập tức từ hiệu ứng 'poison' trên mục tiêu.
    if 'poison' in target.get('status', {}):
        dot_damage = int(target['max_hp'] * 0.04)
        instant_damage = int(dot_damage * params['instant_dot_damage_multiplier'])
        target['hp'] = clamp(target['hp'] - instant_damage, 0, target['max_hp'])
        slow_print(f"  -> Độc tố phát tác, gây {instant_damage} sát thương ngay lập tức!")
        # logic: Tăng thời gian hiệu lực của hiệu ứng độc hiện có.
        target['status']['poison']['turns'] += params['duration_increase']
        slow_print(f"  -> Thời gian trúng độc của {target['name']} đã bị kéo dài!")

def _handle_combo_blind(actor, target, combo_data, details):
    # note: Xử lý combo "Liên Kích Bóng Tối", áp dụng hiệu ứng làm mù cho kẻ địch với đòn đánh tiếp theo.
    _display_combo_banner(combo_data['name'])
    slow_print(f"{BRIGHT_MAGENTA}{combo_data['description']}{RESET}")
    # logic: Áp dụng hiệu ứng làm mù cho mục tiêu.
    apply_status_effect(target, 'blind', 1, owner=actor, actor_type=details['actor_type'])
    slow_print(f"  -> {BRIGHT_YELLOW}Đòn đánh tiếp theo sẽ làm mù kẻ địch!{RESET}")

def _handle_combo_def_break(actor, target, combo_data, details):
    # note: Xử lý combo "Phá Kết Giới", làm giảm giáp của kẻ địch cho đòn đánh tiếp theo.
    _display_combo_banner(combo_data['name'])
    slow_print(f"{BRIGHT_MAGENTA}{combo_data['description']}{RESET}")
    # logic: Thêm bonus xuyên giáp 50% cho đòn đánh kích hoạt combo.
    if 'temp_bonuses' not in details: details['temp_bonuses'] = {}
    details['temp_bonuses']['armor_penetration_bonus'] = 0.5
    slow_print(f"  -> {BRIGHT_YELLOW}Đòn đánh tiếp theo sẽ bỏ qua 50% giáp!{RESET}")

def _handle_combo_crit_damage_stun(actor, target, combo_data, details):
    # note: Xử lý combo "Chuỗi Kích Tử Thần", đảm bảo đòn đánh tiếp theo chí mạng và có khả năng gây choáng.
    _display_combo_banner(combo_data['name'])
    slow_print(f"{BRIGHT_MAGENTA}{combo_data['description']}{RESET}")
    # logic: Đảm bảo đòn đánh kích hoạt combo là chí mạng và tăng tỉ lệ gây choáng.
    details['crit_hit'] = True
    details['stun_chance_bonus'] = 0.3
    slow_print(f"  -> {BRIGHT_YELLOW}Đòn đánh tiếp theo chắc chắn sẽ chí mạng và có khả năng gây choáng!{RESET}")

def _handle_combo_stun_aoe(actor, target, combo_data, details):
    # note: Xử lý combo "Vụ Nổ Nguyên Tố", gây choáng cho mục tiêu và các linh thú xung quanh.
    _display_combo_banner(combo_data['name'])
    slow_print(f"{BRIGHT_MAGENTA}{combo_data['description']}{RESET}")
    # logic: Áp dụng hiệu ứng choáng cho mục tiêu chính và tất cả các linh thú của nó.
    targets_to_stun = [target] + target.get('summons', [])
    for t in targets_to_stun:
        if roll_chance(0.5): apply_status_effect(t, 'stun', 1, owner=actor, actor_type=details['actor_type'])
        slow_print(f"   -> {t['name']} bị choáng bởi vụ nổ!{RESET}")

def _handle_combo_holy_burst(actor, target, combo_data, details):
    # note: Xử lý combo "Thánh Quang Phản Kích", hồi phục HP cho người chơi và gây sát thương.
    _display_combo_banner(combo_data['name'])
    slow_print(f"{BRIGHT_MAGENTA}{combo_data['description']}{RESET}")
    # logic: Hồi phục 10% máu tối đa cho người chơi.
    heal_amount = int(actor['max_hp'] * 0.1)
    actor['hp'] = clamp(actor['hp'] + heal_amount, 0, actor['max_hp'])
    slow_print(f"  -> {actor['name']} hồi {heal_amount} HP!{RESET}")

def _handle_combo_fortress_counter(actor, target, combo_data, details):
    # note: Xử lý combo "Pháo Đài Phản Kích", tăng cường sức mạnh cho đòn phản công tiếp theo và có khả năng gây choáng.
    _display_combo_banner(combo_data['name'])
    slow_print(f"{BRIGHT_MAGENTA}{combo_data.get('description')}{RESET}")

    params = combo_data['params']
    # logic: Tăng cường sát thương cho đòn phản công hiện có.
    if 'counter_stance' in actor.get('status', {}):
        actor['status']['counter_stance']['power'] *= params['counter_damage_multiplier']
        slow_print(f"  -> Sát thương phản đòn được tăng cường!")
    # logic: Có cơ hội gây choáng cho mục tiêu.
    if roll_chance(params['stun_chance']):
        apply_status_effect(target, 'stun', 1, owner=actor, actor_type=details['actor_type'])

def _handle_combo_soul_imprisonment(actor, target, combo_data, details):
    # note: Xử lý combo "Giam Cầm Linh Hồn", áp dụng hiệu ứng chặn hồi máu cho mục tiêu.
    _display_combo_banner(combo_data['name'])
    slow_print(f"{BRIGHT_MAGENTA}{combo_data['description']}{RESET}")
    params = combo_data['params']
    # logic: Áp dụng hiệu ứng chặn hồi máu trong một khoảng thời gian nhất định.
    apply_status_effect(target, 'healing_block', params['duration'], owner=actor, actor_type=details['actor_type'])

def _handle_combo_runic_overload(actor, target, combo_data, details):
    # note: Xử lý combo "Cổ Ngữ Quá Tải", gây sát thương lan dựa trên sức mạnh của đòn đánh chính.
    _display_combo_banner(combo_data['name'])
    slow_print(f"{BRIGHT_MAGENTA}{combo_data['description']}{RESET}")
    params = combo_data['params']
    # logic: Tính toán sát thương chính (từ Giải Phóng Cổ Ngữ) và sát thương lan cho các mục tiêu phụ.
    main_damage = int(actor.get('base_attack', 10) * 1.2 + actor.get('rune_points', 0) * actor.get('base_attack', 10) * 0.8)
    splash_damage = int(main_damage * params['splash_multiplier'])

    other_targets = [t for t in details.get('all_targets', []) if t != target]
    if other_targets:
        slow_print(f"  -> Năng lượng quá tải lan ra xung quanh!")
        for other in other_targets:
            other['hp'] = clamp(other['hp'] - splash_damage, 0, other['max_hp'])
            slow_print(f"  -> {other['name']} nhận {splash_damage} sát thương lan! ({other['hp']}/{other['max_hp']} HP){RESET}")

def _handle_combo_annihilating_arrow_rain(actor, target, combo_data, details):
    # note: Xử lý combo "Mưa Tên Hủy Diệt", tăng cường sát thương và áp dụng hiệu ứng chảy máu nếu mục tiêu bị đánh dấu.
    _display_combo_banner(combo_data['name'])
    slow_print(f"{BRIGHT_MAGENTA}{combo_data['description']}{RESET}")
    
    # logic: Nếu mục tiêu bị hiệu ứng 'marked', đòn đánh sẽ chí mạng, bỏ qua giáp và gây chảy máu.
    if 'marked' in target.get('status', {}):
        slow_print(f"  -> Mũi tên nhắm vào điểm yếu, gây sát thương chí mạng!")
        details['crit_hit'] = True
        if 'temp_bonuses' not in details: details['temp_bonuses'] = {}
        details['temp_bonuses']['armor_penetration_bonus'] = 0.5
        apply_status_effect(target, 'bleeding', 3, owner=actor, actor_type=details['actor_type'])

def _handle_combo_ultimate_sacrifice(actor, target, combo_data, details):
    # note: Xử lý combo "Hiến Tế Tối Thượng", hiến tế một linh thú để cường hóa các linh thú còn lại.
    _display_combo_banner(combo_data['name'])
    slow_print(f"{BRIGHT_MAGENTA}{combo_data['description']}{RESET}")
    params = combo_data['params']
    
    # logic: Tìm linh thú đang trong trạng thái "buffed" để hiến tế.
    pet_to_sacrifice = next((p for p in actor.get('summons', []) if 'buffed' in p.get('status', {})), None)
    if not pet_to_sacrifice:
        slow_print("  -> Không có linh thú nào đang cuồng nộ để hiến tế!")
        return

    slow_print(f"  -> {pet_to_sacrifice['name']} tan biến vào hư không, truyền sức mạnh cho đồng đội!")
    pet_to_sacrifice['hp'] = 0 # logic: Linh thú bị hiến tế sẽ mất HP và bị loại bỏ.

    remaining_summons = [p for p in actor.get('summons', []) if p['hp'] > 0]
    for pet in remaining_summons:
        pet['attack'] = int(pet.get('base_attack', 10) * params['atk_multiplier'])
        shield_amount = int(pet['max_hp'] * params['shield_ratio'])
        apply_status_effect(pet, 'damage_shield', 99, custom_data={'amount': shield_amount})
        slow_print(f"  -> {pet['name']} được cường hóa sức mạnh và nhận một lớp khiên bảo vệ!")

def _handle_combo_sacred_judgment(actor, target, combo_data, details):
    # note: Xử lý combo "Phán Quyết Thiêng Liêng", tăng cường hiệu quả hồi máu của kỹ năng và có khả năng nguyền rủa mục tiêu.
    _display_combo_banner(combo_data['name'])
    slow_print(f"{BRIGHT_MAGENTA}{combo_data['description']}{RESET}")
    params = combo_data['params']
    # logic: Tăng cường hiệu quả hồi máu của kỹ năng kích hoạt.
    if 'temp_bonuses' not in details: details['temp_bonuses'] = {}
    details['temp_bonuses']['heal_multiplier'] = params['heal_multiplier']
    slow_print(f"  -> Hiệu quả hồi máu được tăng cường!")
    # logic: Có cơ hội áp dụng hiệu ứng "cursed" lên mục tiêu.
    if roll_chance(params['curse_chance']):
        apply_status_effect(target, 'cursed', 2, owner=actor, actor_type=details['actor_type'])