# d:\testSomething\combat\status_effects.py
from utils.helper import clamp , roll_chance
from data.skills import SKILLS_DICT # Import để lấy thông tin skill
from data.status_effects_data import STATUS_EFFECTS_DATA # Import "bộ não" mới
from utils.display import slow_print, BRIGHT_RED, BRIGHT_GREEN, BRIGHT_YELLOW, BRIGHT_CYAN, RESET, BRIGHT_MAGENTA

def process_status_effects(actor, actor_type='PLAYER'):
    """Xử lý các hiệu ứng trạng thái vào đầu lượt của actor."""
    # --- SETUP ---
    color = BRIGHT_GREEN if actor_type == 'PLAYER' else (BRIGHT_RED if actor_type == 'MONSTER' else BRIGHT_CYAN)
    prefix = f"{color}[STATUS]{RESET}"
    effects_to_remove = []

    # Tạo một bản sao để tránh lỗi thay đổi dict trong lúc duyệt
    status_items = list(actor.get('status', {}).items())

    # --- XỬ LÝ HIỆU ỨNG TỪ TRANG BỊ (LEGENDARY) ---
    has_demon_persistence = any(item.get('legendary_effect') == 'demon_persistence' for item in actor.get('equipment', {}).values() if item)
    if has_demon_persistence and actor['hp'] / actor['max_hp'] < 0.25:
        regen_amount = int(actor['max_hp'] * 0.01)
        actor['hp'] = clamp(actor['hp'] + regen_amount, 0, actor['max_hp'])
        slow_print(f"{prefix} {BRIGHT_MAGENTA}[LEGENDARY] Sự Bền Bỉ Của Quỷ Dữ hồi {regen_amount} HP!{RESET}")

    has_soul_eater = any(item.get('legendary_effect') == 'soul_eater' for item in actor.get('equipment', {}).values() if item)

    # --- XỬ LÝ HIỆU ỨNG TRẠNG THÁI (DATA-DRIVEN) ---
    for effect, data in status_items:
        effect_data = STATUS_EFFECTS_DATA.get(effect)
        owner = data.get('owner')

        # 1. Xử lý logic theo loại hiệu ứng
        if effect_data:
            effect_type = effect_data.get('type')
            
            # a. Gây sát thương theo thời gian (DoT)
            if effect_type == 'dot':
                stacks = data.get('stacks', 1) # Lấy số stack, mặc định là 1
                dot_dmg = 0
                # --- SỬA LỖI: Tính sát thương độc dựa trên ATK của người gây ra ---
                if effect == 'poison' and owner:
                    # Sát thương độc = 25% ATK của người gây ra, nhân với số stack
                    dot_dmg = int(owner.get('attack', 10) * 0.25 * stacks)
                else:
                    # Logic cũ cho các hiệu ứng DoT khác (dựa trên %HP)
                    dot_value = effect_data.get('dot_value', 0)
                    # Sát thương cơ bản nhân với số stack
                    dot_dmg = int(actor['max_hp'] * dot_value * stacks)

                # Cường hóa bởi chỉ số của người gây ra
                if owner and owner.get('debuff_potency', 1.0) > 1.0:
                    dot_dmg = int(dot_dmg * owner['debuff_potency'])
                # --- CẢI TIẾN: Tích hợp "Cường độ Nguyền rủa" vào sát thương DoT ---
                if owner and 'Nhà Nguyền Rủa' in owner.get('class', ''):
                    curse_intensity_bonus = owner.get('curse_intensity', 1.0) # Lấy toàn bộ giá trị
                    dot_dmg = int(dot_dmg * curse_intensity_bonus)
                    # Thông báo này có thể thêm vào để làm rõ hiệu ứng
                    # slow_print(f"   -> {BRIGHT_RED}Lời nguyền được cường hóa, gây thêm sát thương!{RESET}")
                
                actor['hp'] = clamp(actor['hp'] - dot_dmg, 0, actor['max_hp'])
                message = effect_data.get('on_process_message', "{target_name} chịu ảnh hưởng từ {effect_name}, mất {damage} HP!")
                # Truyền 'stacks' vào thông báo
                slow_print(prefix + " " + color + message.format(target_name=actor['name'], effect_name=effect_data.get('name'), damage=dot_dmg, stacks=stacks) + RESET)

                # Xử lý hiệu ứng Kẻ Nuốt Chửng Linh Hồn
                if has_soul_eater and owner:
                    lifesteal = int(dot_dmg * 0.1) # Hút 10% sát thương DoT
                    owner['hp'] = clamp(owner['hp'] + lifesteal, 0, owner['max_hp'])
                    slow_print(f"{prefix} {BRIGHT_MAGENTA}[LEGENDARY] Kẻ Nuốt Chửng Linh Hồn hút {lifesteal} HP cho {owner['name']}!{RESET}")

            # b. Khống chế (Control)
            elif effect_type == 'control':
                # Logic mất lượt đã được xử lý trong battle.py, ở đây chỉ hiển thị thông báo
                message = effect_data.get('on_process_message', "{target_name} bị khống chế và mất lượt!")
                slow_print(prefix + " " + color + message.format(target_name=actor['name']) + RESET)

            # c. Thay đổi chỉ số (Stat Mod) - Logic áp dụng đã chuyển sang battle.py, ở đây không cần làm gì

        # 2. Giảm thời gian hiệu lực
        if 'turns' in data:
            data['turns'] -= 1
            if data['turns'] <= 0:
                effects_to_remove.append(effect)

    # --- DỌN DẸP ---
    for effect in effects_to_remove:
        if effect in actor['status']:
            effect_data = STATUS_EFFECTS_DATA.get(effect)
            del actor['status'][effect]
            # --- Cơ chế mới cho Chiến binh: Reset Nộ sau khi Cuồng Nộ ---
            if effect == 'berserk':
                actor['rage'] = 0

            if effect_data and effect_data.get('on_expire_message'):
                message = effect_data.get('on_expire_message', "Hiệu ứng {effect_name} trên {target_name} đã kết thúc.")
                slow_print(prefix + " " + color + message.format(target_name=actor['name'], effect_name=effect_data.get('name')) + RESET)
            else:
                slow_print(f"{prefix} {color}Hiệu ứng '{effect}' trên {actor['name']} đã kết thúc.{RESET}")

def apply_status_effect(target, effect, turns, owner=None, actor_type='PLAYER', custom_data=None):
    """Áp dụng hiệu ứng trạng thái lên mục tiêu."""
    color = BRIGHT_GREEN if actor_type == 'PLAYER' else (BRIGHT_RED if actor_type == 'MONSTER' else BRIGHT_CYAN)
    prefix = f"{color}[STATUS]{RESET}"
    if 'status' not in target: target['status'] = {}

    effect_data = STATUS_EFFECTS_DATA.get(effect, {})
    is_stackable = effect_data.get('stackable', False)

    # Cường hóa thời gian hiệu lực từ chỉ số của người gây ra
    if owner and 'Nhà Nguyền Rủa' in owner.get('class', '') and effect in ['bleeding', 'decay', 'cursed', 'poison', 'weakened']:
        curse_intensity_bonus = owner.get('curse_intensity', 1.0) - 1.0 # Ví dụ: 1.2 -> 0.2
        extra_turns = round(turns * curse_intensity_bonus) # 1.2 intensity -> +20% duration
        turns += extra_turns

    # Xử lý logic áp dụng/làm mới/cộng dồn
    if effect in target['status'] and not is_stackable:
        # Nếu hiệu ứng đã tồn tại và không cộng dồn -> Làm mới thời gian
        target['status'][effect]['turns'] = max(target['status'][effect].get('turns', 0), turns)
        slow_print(f"{prefix} {color}Hiệu ứng '{effect_data.get('name', effect)}' trên {target['name']} được làm mới!{RESET}")
    else:
        # Áp dụng hiệu ứng mới hoặc cộng dồn
        status_data = {'turns': turns, 'owner': owner}
        if custom_data:
            status_data.update(custom_data)

        # Xử lý cộng dồn (stacking) hoặc cộng giá trị (accumulating)
        if effect in target['status']:
            if is_stackable: # Cộng dồn số stack
                current_stacks = target['status'][effect].get('stacks', 1)
                max_stacks = effect_data.get('max_stacks', 99) # Giới hạn stack, mặc định là 99
                if current_stacks < max_stacks:
                    target['status'][effect]['stacks'] = current_stacks + 1
                else:
                    slow_print(f"{prefix} {color}Hiệu ứng '{effect_data.get('name', effect)}' đã đạt số cộng dồn tối đa!{RESET}")
                target['status'][effect]['turns'] = max(target['status'][effect].get('turns', 0), turns)
            elif effect_data.get('accumulate_value'): # Cộng dồn giá trị (ví dụ: khiên)
                value_key = effect_data.get('value_key', 'amount')
                current_value = target['status'][effect].get(value_key, 0)
                added_value = custom_data.get(value_key, 0)
                target['status'][effect][value_key] = current_value + added_value
        else: # Áp dụng hiệu ứng mới
            target['status'][effect] = status_data
            if is_stackable:
                target['status'][effect]['stacks'] = 1 # Bắt đầu với 1 stack

        # Hiển thị thông báo
        if effect_data.get('show_apply_message', True):
            target['status'][effect]['turns'] = max(target['status'][effect].get('turns', 0), turns)
            message = effect_data.get('on_apply_message', "{target_name} bị ảnh hưởng bởi {effect_name}!")
            # Format thông báo với các giá trị tùy chỉnh nếu có
            format_args = {**target, **(custom_data or {}), 'target_name': target['name'], 'effect_name': effect_data.get('name', effect), 'owner_name': owner['name'] if owner else '', 'stacks': target['status'][effect].get('stacks', 1), 'turns': turns}
            slow_print(prefix + " " + color + message.format(**format_args) + RESET)