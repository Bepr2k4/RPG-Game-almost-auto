import random
from utils.helper import clamp, roll_chance
from utils.display import slow_print, BRIGHT_RED, BRIGHT_GREEN, BRIGHT_YELLOW, BRIGHT_CYAN, RESET, BRIGHT_MAGENTA
from combat.status_effects import apply_status_effect


def _handle_attack(actor, target, dmg, details):
    # note: Xử lý đòn tấn công cơ bản, bao gồm tính toán sát thương, áp dụng hiệu ứng và cơ chế đặc trưng của các lớp.
    prefix, color, actor_type = details['prefix'], details['color'], details['actor_type']
    skill_damage_type = details.get('damage_type', 'Physical') # logic: Lấy loại sát thương từ chi tiết kỹ năng, mặc định là Vật lý.

    # logic: Cơ chế Chiến binh: Tích Nộ khi gây sát thương.
    if actor_type == 'PLAYER' and 'Chiến binh' in actor.get('class', ''):
        # logic: Nộ chỉ tích lũy khi gây sát thương, không phải khi bị đỡ/né. Logic tích nộ được thêm sau khi tính toán sát thương cuối cùng.
        # logic: Tăng lượng Nộ nhận được khi tấn công dựa trên sát thương gây ra và hệ số sức mạnh Nộ.
        rage_power_multiplier = actor.get('rage_power', 1.0)
        rage_gain = clamp(int(dmg * 0.25 * rage_power_multiplier), 2, 20)
        if rage_gain > 0:
            actor['rage'] = clamp(actor.get('rage', 0) + rage_gain, 0, 100)
            slow_print(f"   -> {BRIGHT_RED}{actor['name']} nhận {rage_gain} Nộ khí khi tấn công! (Tổng: {actor['rage']}){RESET}")

    # logic: Xử lý các cơ chế đặc trưng của các lớp khi tấn công (đã được chuyển vào kỹ năng chuyên biệt).
    if details['actor_type'] == 'PLAYER':
        player_class = actor.get('class')

    # logic: Cơ chế Chiến Binh Cổ Ngữ: Khắc Cổ Ngữ khi tấn công (chỉ áp dụng cho người chơi).
    if details['actor_type'] == 'PLAYER':
        player_class_name = actor.get('class', '')
        if 'Chiến Binh Cổ Ngữ' in player_class_name:
            stacks_to_gain = 1
            # logic: Có cơ hội nhận thêm Cổ Ngữ dựa trên chỉ số 'rune_charge_speed'.
            if roll_chance((actor.get('rune_charge_speed', 1.0) - 1.0) * 0.5):
                stacks_to_gain = 2
            
            current_points = actor.get('rune_points', 0)
            max_stacks = 5
            if current_points < max_stacks:
                actor['rune_points'] = min(current_points + stacks_to_gain, max_stacks)
                slow_print(f"{prefix} {BRIGHT_CYAN}{actor['name']} khắc {stacks_to_gain} Cổ Ngữ khi tấn công! (Hiện có: {actor['rune_points']}){RESET}")

    # logic: Nếu người tấn công bị mù, có cơ hội đánh trượt.
    if 'blind' in actor.get('status', {}):
        if roll_chance(0.5): # logic: 50% cơ hội đánh trượt khi bị mù.
            slow_print(f"{prefix} {color}{actor['name']} bị mù và đánh trượt!{RESET}")
            return

    # note: Xử lý cơ chế Khiên Phản Công của mục tiêu.
    if 'counter_stance' in target.get('status', {}):
        del target['status']['counter_stance']
        # logic: Sát thương phản công dựa trên sát thương cơ bản của người tấn công.
        counter_dmg = int(actor.get('base_attack', 10) * 0.8)
        # note: Gây sát thương lên người tấn công (actor).
        actor['hp'] = clamp(actor['hp'] - counter_dmg, 0, actor['max_hp'])
        slow_print(f"{BRIGHT_CYAN}[COUNTER] {target['name']} phản công, gây {counter_dmg} sát thương cho {actor['name']}!{RESET}")
        dmg = 0 # logic: Đòn tấn công ban đầu bị chặn hoàn toàn.
        block_hit = True # logic: Coi như đòn tấn công đã bị đỡ thành công.
        # logic: Cập nhật thống kê 'total_damage_blocked' cho thử thách.
        if 'stats_snapshot' not in target: target['stats_snapshot'] = {}
        target['stats_snapshot']['total_damage_blocked'] = target['stats_snapshot'].get('total_damage_blocked', 0) + counter_dmg
    
    # logic: Xử lý việc nhận sát thương và các cơ chế liên quan, sau khi đã xử lý các phản đòn.
    # logic: Cơ chế Chiến binh: nhận Lòng Hận Thù khi bị tấn công.
    if 'Chiến binh' in target.get('class', '') and dmg > 0:
        rage_power_multiplier = target.get('rage_power', 1.0)
        # logic: Lượng Nộ nhận được dựa trên sát thương nhận vào và hệ số sức mạnh Nộ của mục tiêu.
        rage_gain = clamp(int(dmg * 0.5 * rage_power_multiplier), 3, 25)
        target['rage'] = clamp(target.get('rage', 0) + rage_gain, 0, 100)
        slow_print(f"   -> {BRIGHT_RED}{target['name']} biến đau thương thành {rage_gain} Nộ khí! (Tổng: {target['rage']}){RESET}")

    # logic: Xử lý tấn công từ trạng thái tàng hình.
    crit_hit = False
    has_eternal_shadow = any(item.get('legendary_effect') == 'eternal_shadow' for item in actor.get('equipment', {}).values() if item)

    if 'stealth' in actor.get('status', {}):
        slow_print(f"{BRIGHT_CYAN}[STEALTH] {actor['name']} tấn công từ trong bóng tối!{RESET}")

        # logic: Hiệu ứng set "Bóng Đêm" (3 món) tăng sát thương.
        set_effects = actor.get('set_effects', {})
        if 'Bóng Đêm' in set_effects and 3 in set_effects['Bóng Đêm']:
            dmg = int(dmg * 1.2)
            slow_print(f"   -> {BRIGHT_CYAN}[SET BONUS] Bóng Đêm: Sát thương tăng 20%!{RESET}")
        
        # logic: Tăng sát thương đòn đánh từ tàng hình dựa trên chỉ số "Thân thuộc Bóng tối".
        shadow_affinity_bonus = actor.get('shadow_affinity', 1.0)
        dmg = int(dmg * shadow_affinity_bonus)
        slow_print(f"   -> {BRIGHT_MAGENTA}[Thân thuộc Bóng tối] Đòn đánh được cường hóa bởi bóng đêm!{RESET}")

        crit_hit = True # logic: Đòn tấn công từ tàng hình luôn chí mạng.
        # logic: Hiệu ứng set "Bóng Đêm" (4 món) có cơ hội tái tàng hình.
        if 'Bóng Đêm' in set_effects and 4 in set_effects['Bóng Đêm'] and roll_chance(0.25):
            slow_print(f"   -> {BRIGHT_CYAN}[SET BONUS] Bóng Đêm: Biến mất vào bóng tối một lần nữa!{RESET}")
        elif not has_eternal_shadow:
            # logic: Người chơi hiện hình sau khi tấn công, trừ khi có hiệu ứng huyền thoại "Eternal Shadow".
            del actor['status']['stealth']

    # logic: Kiểm tra và xử lý khả năng ngắt phép nếu mục tiêu đang niệm chú.
    if 'casting' in target.get('status', {}):
        if roll_chance(0.5): # logic: 50% cơ hội ngắt phép.
            del target['status']['casting']
            slow_print(f"{BRIGHT_YELLOW}[INTERRUPT] {actor['name']} đã ngắt niệm chú của {target['name']}!{RESET}")

    # logic: Kiểm tra và giảm sát thương nếu mục tiêu đang có hiệu ứng "Thánh Quang Hộ Thể".
    if 'holy_shield' in target.get('status', {}):
        dmg = int(dmg * 0.5) # logic: Giảm 50% sát thương nhận vào.
        slow_print(f"{BRIGHT_YELLOW}[BUFF] Thánh Quang Hộ Thể của {target['name']} hấp thụ một phần sát thương!{RESET}")

    # logic: Kiểm tra và kích hoạt hiệu ứng huyền thoại "Lá Chắn Thánh Quang".
    has_holy_bulwark = any(item.get('legendary_effect') == 'holy_bulwark' for item in target.get('equipment', {}).values() if item)
    if has_holy_bulwark and roll_chance(actor.get('crit',0)) and 'damage_shield' not in target.get('status', {}):
        shield_amount = int(target['max_hp'] * 0.2) # logic: Lượng khiên được tạo dựa trên 20% máu tối đa của mục tiêu.
        apply_status_effect(target, 'damage_shield', 2, owner=actor, actor_type=details['actor_type'], custom_data={'amount': shield_amount})
        slow_print(f"{BRIGHT_YELLOW}[LEGENDARY] Lá Chắn Thánh Quang kích hoạt, tạo khiên {shield_amount} HP!{RESET}")

    # logic: Xử lý các kỹ năng huyết thống bị động.
    # logic: 1. "Dòng Chảy Bí Ẩn" (của người tấn công): có cơ hội gây thêm sát thương nổ.
    if 'Dòng Chảy Bí Ẩn' in [s.get('name') for s in actor.get('skills', [])] and roll_chance(0.2):
        explosion_dmg = int(actor['attack'] * 0.3)
        target['hp'] = clamp(target['hp'] - explosion_dmg, 0, target['max_hp'])
        slow_print(f"{BRIGHT_MAGENTA}[HUYẾT THỐNG] Dòng Chảy Bí Ẩn phát nổ, gây thêm {explosion_dmg} sát thương!{RESET}")

    # logic: 2. "Máu Thù Hận" (của người bị tấn công): phản lại một phần sát thương.
    if 'Máu Thù Hận' in [s.get('name') for s in target.get('skills', [])] and dmg > 0:
        reflection_dmg = int(dmg * 0.15)
        actor['hp'] = clamp(actor['hp'] - reflection_dmg, 0, actor['max_hp'])
        slow_print(f"{BRIGHT_MAGENTA}[HUYẾT THỐNG] Máu Thù Hận của {target['name']} phản lại {reflection_dmg} sát thương!{RESET}")

    # logic: 3. "Mắt Ưng Huyết Lệ" (của người tấn công): có cơ hội đánh dấu mục tiêu.
    if 'Mắt Ưng Huyết Lệ' in [s.get('name') for s in actor.get('skills', [])] and roll_chance(0.15):
        slow_print(f"{BRIGHT_MAGENTA}[HUYẾT THỐNG] Mắt Ưng Huyết Lệ của {actor['name']} đánh dấu mục tiêu!{RESET}")
        apply_status_effect(target, 'blood_mark', 3, owner=actor, actor_type=details['actor_type'])

    # logic: 4. "Cổ Ngữ Huyết Thệ" (của người tấn công): tăng cường sát thương nếu là kỹ năng Giải Phóng Cổ Ngữ.
    if details['action'] == 'Giải Phóng Cổ Ngữ' and 'Cổ Ngữ Huyết Thệ' in [s.get('name') for s in actor.get('skills', [])]:
        detonation_dmg = int(dmg * 0.2) # logic: Gây thêm 20% sát thương.
        dmg += detonation_dmg
        slow_print(f"{BRIGHT_MAGENTA}[HUYẾT THỐNG] Cổ Ngữ Huyết Thệ bùng nổ, tăng cường sức mạnh đòn đánh!{RESET}")

    # logic: Hệ thống tinh thần: Áp dụng hiệu ứng tinh thần lên hành động hiện tại.
    if actor.get('morale', {}).get('fear', 0) > 10:
        fear_reduction = actor['morale']['fear'] / 100 * 0.5
        dmg = int(dmg * (1 - fear_reduction))
        slow_print(f"{BRIGHT_YELLOW}[MORALE] {actor['name']} bị nỗi sợ hãi làm giảm sát thương!{RESET}")
    
    original_crit = actor.get('crit', 0)
    if actor.get('morale', {}).get('resolve', 0) > 10:
        resolve_bonus = actor['morale']['resolve'] / 100 * 0.1
        actor['crit'] = clamp(actor['crit'] + resolve_bonus, 0, 1)
        slow_print(f"{BRIGHT_CYAN}[MORALE] {actor['name']} với ý chí kiên cường, tăng cơ hội chí mạng!{RESET}")
    
    # logic: Xử lý trạng thái "Điên cuồng" (Madness).
    # note: Trạng thái điên cuồng không nên kích hoạt nếu đòn đánh được đảm bảo chí mạng từ combo.
    if actor.get('morale', {}).get('madness', 0) > 15 and roll_chance(0.15) and not details.get('crit_hit'):
        slow_print(f"{BRIGHT_RED}[MORALE] {actor['name']} trở nên điên cuồng và tấn công một cách hỗn loạn!{RESET}")
        dmg = int(dmg * 1.2)
        actor['defense'] = int(actor.get('base_defense', 0) * 0.8)

    # thuật toán: Tính toán sát thương cuối cùng dựa trên các yếu tố như chí mạng, đỡ đòn, né tránh.
    crit_hit = crit_hit or roll_chance(actor.get('crit',0))
    # note: Đòn đánh chí mạng từ combo không thể bị đỡ hoặc né.
    block_hit = roll_chance(target.get('block_chance', 0)) and not details.get('crit_hit')
    evade_hit = roll_chance(target.get('evasion',0)) and not block_hit

    if crit_hit: dmg = int(dmg * actor.get('crit_damage', 1.5))
    if evade_hit or block_hit: dmg = 0

    target['hp'] = clamp(target['hp'] - dmg, 0, target['max_hp'])
    
    if crit_hit and dmg > 0: slow_print(f"{prefix} {color}{actor['name']} gây {BRIGHT_RED}💥 CRIT {dmg}{color} sát thương cho {target['name']} ({target['hp']}/{target['max_hp']} HP){RESET}")
    elif block_hit: slow_print(f"{prefix} {color}{actor['name']} tấn công nhưng {target['name']} {BRIGHT_CYAN}🛡️ ĐỠ ĐÒN{color} thành công! (0 Sát thương){RESET}")
    elif evade_hit: slow_print(f"{prefix} {color}{actor['name']} tấn công nhưng {target['name']} {BRIGHT_GREEN}💨 NÉ TRÁNH{color}! ({target['hp']}/{target['max_hp']} HP){RESET}")
    else: slow_print(f"{prefix} {color}{actor['name']} gây {dmg} sát thương cho {target['name']} ({target['hp']}/{target['max_hp']} HP){RESET}")

    if dmg > 0:
        damage_percent = dmg / target['max_hp']
        if damage_percent > 0.2: target['morale']['fear'] = clamp(target['morale']['fear'] + damage_percent * 5, 0, 100)
        if target['hp'] / target['max_hp'] < 0.25: target['morale']['madness'] = clamp(target['morale']['madness'] + 10, 0, 100) # logic: Tăng điểm điên cuồng khi máu thấp.
    # logic: Tăng điểm ý chí cho người phòng thủ thành công.
    if block_hit or evade_hit:
        target['morale']['resolve'] = clamp(target['morale']['resolve'] + 2, 0, 100) # logic: Tăng điểm ý chí khi đỡ hoặc né thành công.
    if actor.get('morale', {}).get('resolve', 0) > 10: actor['crit'] = original_crit

    # logic: Cập nhật stats_snapshot với tổng sát thương gây ra cho các thử thách.
    if 'stats_snapshot' not in actor: actor['stats_snapshot'] = {}
    actor['stats_snapshot']['total_damage_dealt'] = actor['stats_snapshot'].get('total_damage_dealt', 0) + dmg