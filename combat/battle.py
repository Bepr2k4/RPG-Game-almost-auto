import random
import time
from utils.helper import clamp, roll_chance
from utils.display import slow_print, sep_line, BRIGHT_RED, BRIGHT_GREEN, BRIGHT_YELLOW, BRIGHT_CYAN, RESET, ITALIC, BRIGHT_MAGENTA, BRIGHT_BLUE
from utils.display import slow_print, sep_line, BRIGHT_RED, BRIGHT_GREEN, BRIGHT_YELLOW, BRIGHT_CYAN, RESET, ITALIC, BRIGHT_MAGENTA, BRIGHT_BLUE, DIM

# Di chuyển các import cần thiết vào đây
from combat.status_effects import process_status_effects, apply_status_effect
from data.status_effects_data import STATUS_EFFECTS_DATA # Import dữ liệu hiệu ứng
from combat.action_handler import execute_action
from monster.ai import monster_choose_action, monster_choose_target
from player.ai import choose_action as player_choose_action
from loot.system import get_random_loot # Import ở đầu tệp
from utils.display import sep_line # Import thêm

def _reset_stats(actor):
    """Hoàn trả chỉ số về giá trị gốc (base_attack, base_defense, v.v.) trước khi áp dụng các hiệu ứng mới."""
    actor['attack'] = actor.get('base_attack', actor.get('attack', 10))
    actor['defense'] = actor.get('base_defense', actor.get('defense', 0))
    actor['evasion'] = actor.get('base_evasion', actor.get('evasion', 0.05)) # Giả sử có base_evasion
    actor['crit'] = actor.get('base_crit', actor.get('crit', 0.05)) # Giả sử có base_crit
    # Thêm các chỉ số khác cần reset về base nếu có

def _process_skill_cooldowns(actor):
    """Giảm thời gian hồi chiêu của các kỹ năng vào đầu mỗi lượt."""
    if 'skill_cooldowns' not in actor:
        actor['skill_cooldowns'] = {}

    # Xóa cooldown cho defensive_stance nếu đã hết hạn
    if 'defensive_stance_cooldown' in actor.get('status', {}) and actor['status']['defensive_stance_cooldown'].get('turns', 0) <= 0:
        del actor['status']['defensive_stance_cooldown']
    
    # Tạo một bản sao để tránh lỗi khi thay đổi kích thước từ điển trong lúc lặp
    cooldowns_copy = actor['skill_cooldowns'].copy()
    for skill_name, turns_left in cooldowns_copy.items():
        actor['skill_cooldowns'][skill_name] -= 1
        if actor['skill_cooldowns'][skill_name] <= 0:
            del actor['skill_cooldowns'][skill_name]

def _apply_stat_mods_from_status(actor):
    """Áp dụng các thay đổi chỉ số từ các hiệu ứng trạng thái."""
    if 'status' not in actor:
        return

    # Duyệt qua tất cả các hiệu ứng đang có trên actor
    for effect_id, effect_instance_data in actor['status'].items():
        effect_data = STATUS_EFFECTS_DATA.get(effect_id)

        if effect_data and effect_data.get('type') == 'stat_mod':
            stat_mods = effect_data.get('stat_mods', {})
            stacks = effect_instance_data.get('stacks', 1)
            for stat, mod_info in stat_mods.items():
                for i in range(stacks): # Áp dụng hiệu ứng cho mỗi stack
                    if 'multiplier' in mod_info:
                        actor[stat] = actor.get(stat, 0) * mod_info['multiplier']
                    if 'add' in mod_info:
                        actor[stat] = actor.get(stat, 0) + mod_info['add']
                # Có thể thêm các loại modifier khác như 'subtract', 'set_to', v.v.

        # Xử lý các hiệu ứng đặc biệt không nằm trong stat_mod chung

    # Xử lý hiệu ứng từ Cổ Ngữ của Chiến Binh Cổ Ngữ (nếu có)
    if 'rune_charge' in actor.get('status', {}):
        stacks = actor['status']['rune_charge'].get('stacks', 0)
        if stacks > 0:
            # Mỗi stack tăng 3% ATK và 3% DEF
            atk_bonus = 1 + (stacks * 0.03)
            def_bonus = 1 + (stacks * 0.03)
            actor['attack'] *= atk_bonus
            actor['defense'] *= def_bonus

def _begin_turn_updates(actor, actor_type='PLAYER') -> bool:
    """
    Hàm tập trung xử lý tất cả các cập nhật vào đầu lượt.
    Trả về True nếu actor mất lượt, False nếu không.
    """
    _process_skill_cooldowns(actor)
    _reset_stats(actor)
    _apply_stat_mods_from_status(actor) # Áp dụng các thay đổi chỉ số từ buff/debuff
    
    # Kiểm tra hiệu ứng mất lượt TRƯỚC khi xử lý và giảm thời gian
    if 'stun' in actor.get('status', {}) or 'paralyzed' in actor.get('status', {}):
        process_status_effects(actor, actor_type) # Vẫn xử lý để in thông báo và giảm lượt
        return True # Mất lượt

    process_status_effects(actor, actor_type)
    _apply_stat_mods_from_status(actor) # Áp dụng lại để đảm bảo các hiệu ứng mới được tính
    return False # Không mất lượt

def _is_skill_usable(actor, skill_name):
    """Kiểm tra xem một kỹ năng có thể sử dụng được không (cooldown, mana, etc.)."""
    from data.skills import SKILLS_DICT
    if skill_name in actor.get('skill_cooldowns', {}): return False
    mana_cost = SKILLS_DICT.get(skill_name, {}).get('cost', 0)
    if mana_cost > actor.get('mana', 0): return False
    return True

# Bảng màu cho từng hệ quái vật
MONSTER_TYPE_COLORS = {
    "Eldritch": BRIGHT_MAGENTA,
    "Necrotic": BRIGHT_GREEN,
    "Abyssal": BRIGHT_BLUE,
    "Void": BRIGHT_CYAN,
    "Fungal": BRIGHT_GREEN,
    "Mechanical": BRIGHT_YELLOW,
    "Frozen": BRIGHT_CYAN,
    "Electric": BRIGHT_YELLOW,
    "default": BRIGHT_RED
}

def _display_actor_status(actor, actor_type='player'):
    """Hàm phụ để hiển thị thanh HP và trạng thái cho một đối tượng."""
    # --- Hiển thị ASCII cho quái vật ---
    if actor_type == 'monster' and 'ascii' in actor:
        hp_ratio = actor['hp'] / actor['max_hp']
        
        # Chọn ASCII dựa trên %HP
        if hp_ratio < 0.3 and 'low_hp' in actor['ascii']:
            ascii_art = random.choice(actor['ascii']['low_hp'])
        elif hp_ratio < 0.7 and 'damaged_hp' in actor['ascii']:
            ascii_art = random.choice(actor['ascii']['damaged_hp'])
        else:
            ascii_art = random.choice(actor['ascii']['full_hp'])
        
        # Chọn màu dựa trên %HP và hệ
        base_color = MONSTER_TYPE_COLORS.get(actor.get('type', 'default'), MONSTER_TYPE_COLORS['default'])
        if hp_ratio < 0.3:
            final_color = BRIGHT_RED
        elif hp_ratio < 0.6:
            final_color = BRIGHT_YELLOW
        else:
            final_color = base_color

        for line in ascii_art.split('\n'):
            print(f"   {final_color}{line}{RESET}")

    hp_percent = actor['hp'] / actor['max_hp']
    bar_len = 20
    filled_len = int(bar_len * hp_percent)
    bar_color = BRIGHT_GREEN if hp_percent > 0.5 else (BRIGHT_YELLOW if hp_percent > 0.25 else BRIGHT_RED)
    bar = f"{bar_color}{'█' * filled_len}{' ' * (bar_len - filled_len)}{RESET}"

    # Dòng thông tin chính (Tên, Cấp, Thanh HP)
    if actor_type == 'player':
        info_line = f"👤 {actor['name']:<12} (Lv.{actor['level']} {actor['class']})"
    elif actor_type == 'monster' and actor.get('is_boss'):
        info_line = f"👹 {actor['name']:<12} (Lv.{actor.get('level', '??')})"
        # Hiển thị mô tả của Boss
        print(f"   {ITALIC}{actor.get('description', '')}{RESET}")
    elif actor_type == 'monster':
        info_line = f"👹 {actor['name']:<12} (Lv.{actor.get('level', '??')})"
    else: # summon
        info_line = f"   🐾 {actor['name']:<15}"

    hp_line = f"   HP: [{bar}] {int(actor['hp'])}/{int(actor['max_hp'])}"
    print(info_line)
    print(hp_line)

    # --- Hiển thị thanh Mana (nếu có) ---
    if actor.get('max_mana', 0) > 0:
        mana_percent = actor.get('mana', 0) / actor['max_mana']
        mana_bar_len = 20
        mana_filled_len = int(mana_bar_len * mana_percent)
        # Sử dụng màu xanh lam cho thanh mana
        mana_bar = f"{BRIGHT_BLUE}{'█' * mana_filled_len}{' ' * (mana_bar_len - mana_filled_len)}{RESET}"
        mana_line = f"   MP: [{mana_bar}] {int(actor.get('mana', 0))}/{int(actor['max_mana'])}"
        print(mana_line)


    # Dòng trạng thái (nếu có)
    if actor.get('status'): # Sửa lỗi: Hiển thị trạng thái cho cả quái vật
        status_texts = []
        for effect, data in actor['status'].items():
            # Lấy tên hiển thị từ STATUS_EFFECTS_DATA để đảm bảo tính nhất quán
            effect_data = STATUS_EFFECTS_DATA.get(effect, {})
            display_name = effect_data.get('name', effect.replace('_', ' ').title())
            
            # Sửa lỗi: Xác định buff/debuff dựa trên 'type' trong STATUS_EFFECTS_DATA
            effect_type = effect_data.get('type')
            # Coi 'stat_mod' có lợi và 'special' buff là buff, còn lại là debuff
            is_buff = (effect_type == 'stat_mod' and any(mod.get('multiplier', 1) > 1 or mod.get('add', 0) > 0 for mod in effect_data.get('stat_mods', {}).values())) or effect in ['regen', 'stealth', 'counter_stance', 'defensive_stance']
            color = BRIGHT_CYAN if is_buff else BRIGHT_YELLOW # Buff màu xanh, Debuff màu vàng
            
            # Sửa lỗi: Hiển thị cả các hiệu ứng không có 'turns' (như damage_shield)
            if 'turns' in data and data['turns'] > 0:
                status_texts.append(f"{color}{display_name}({data['turns']}){RESET}")
            elif 'amount' in data: # Xử lý cho damage_shield
                status_texts.append(f"{color}{display_name}({data['amount']}){RESET}")
            else: # Hiển thị tên hiệu ứng nếu không có dữ liệu cụ thể
                status_texts.append(f"{color}{display_name}{RESET}")
        
        if status_texts: # Chỉ in dòng FX nếu có hiệu ứng để hiển thị
            print(f"   └─ FX: {', '.join(status_texts)}{RESET}")

    # Hiển thị kỹ năng đang hồi chiêu
    if actor.get('skill_cooldowns'):
        cooldown_texts = [
            f"{DIM}{skill}({turns}){RESET}" for skill, turns in actor['skill_cooldowns'].items()
        ]
        print(f"   └─ CD: {', '.join(cooldown_texts)}")

    # Hiển thị tài nguyên đặc biệt của Player
    if actor_type == 'player':
        resource_texts = []
        if 'rage' in actor and actor['rage'] > 0: resource_texts.append(f"{BRIGHT_RED}Rage: {actor['rage']}/100{RESET}")
        if 'combo_points' in actor and actor['combo_points'] > 0: resource_texts.append(f"{BRIGHT_YELLOW}Combo: {actor['combo_points']}/5{RESET}")
        if 'rune_points' in actor and actor['rune_points'] > 0: resource_texts.append(f"{BRIGHT_CYAN}Rune: {actor['rune_points']}/5{RESET}")
        if 'faith' in actor and actor['faith'] > 0: resource_texts.append(f"{BRIGHT_CYAN}Faith: {actor['faith']}/100{RESET}")
        if resource_texts:
            print(f"   └─ Res: {', '.join(resource_texts)}")

def display_hp_bars(player, monster, turn):
    """Hiển thị giao diện chiến đấu chuyên nghiệp hơn."""
    sep_line("═", f" Turn {turn} ")
    
    # Hiển thị thông tin Player
    _display_actor_status(player, 'player')

    # Hiển thị thông tin các linh thú của Player
    if player.get('summons'):
        for pet in player['summons']:
            _display_actor_status(pet, 'summon')

    print() # In một dòng trống để ngăn cách

    # Hiển thị thông tin Monster
    _display_actor_status(monster, 'monster')

    # Hiển thị thông tin các đệ tử của Monster
    if monster.get('summons'):
        for minion in monster['summons']:
            _display_actor_status(minion, 'summon')
    
    sep_line("═")

def player_turn(player, monster, region): # Sửa lại tên hàm cho rõ ràng
    """Player AI quyết định action và thực hiện. Có xử lý status."""
    # SỬA LỖI: Import execute_action ở đầu hàm để tránh UnboundLocalError
    from combat.action_handler import execute_action

    lost_turn = _begin_turn_updates(player, 'PLAYER')
    if player['hp'] <= 0 or lost_turn:
        # Message for stun/paralyzed is already printed by process_status_effects
        return

    # --- LOGIC 1 NHANH + 2 THƯỜNG ---
    # 1. Hành động nhanh
    quick_action_choice = player_choose_action(player, [], [monster], action_type_filter='quick')
    if quick_action_choice:
        slow_print(f"\n{BRIGHT_CYAN}[QUICK ACTION]{RESET}")
        execute_action(player, monster, quick_action_choice.get('name', 'attack'), region, actor_type='PLAYER', details={})
        winner = check_battle_end(player, monster)
        if winner:
            return

    # 2. Hai hành động thường
    for i in range(2):
        slow_print(f"\n{BRIGHT_GREEN}--- Hiệp chính {i+1} của {player['name']} ---{RESET}")

        # AI sẽ lấy hành động từ kế hoạch hoặc quyết định mới
        action_choice = player_choose_action(player, [], [monster], action_type_filter='normal')

        if action_choice is None:
            action_choice = {'name': 'attack'}

        # Thực thi hành động
        details_after_action = {}
        execute_action(player, monster, action_choice.get('name', 'attack'), region, actor_type='PLAYER', details=details_after_action)

        # --- KIỂM TRA KÍCH HOẠT BÙNG NỔ NGUYÊN TỐ (SAU MỖI HÀNH ĐỘNG) ---
        if 'Pháp sư' in player.get('class', '') and player.get('elemental_stacks', 0) >= 5:
            slow_print(f"\n{BRIGHT_MAGENTA}*** NĂNG LƯỢNG NGUYÊN TỐ ĐẠT ĐẾN ĐỈNH ĐIỂM! ***{RESET}")
            player['elemental_stacks'] = 0 # Reset điểm
            # Thực thi kỹ năng Bùng Nổ Nguyên Tố ngay lập tức, không tốn hiệp
            execute_action(player, monster, 'Bùng Nổ Nguyên Tố', region, actor_type='PLAYER')
            # Kiểm tra xem trận đấu đã kết thúc sau khi bùng nổ chưa
            winner = check_battle_end(player, monster)
            if winner:
                # Nếu đã có người thắng, thoát khỏi vòng lặp hành động
                break

        # Thêm một khoảng nghỉ nhỏ giữa 2 hiệp
        time.sleep(0.5)

    # --- CÁC CẬP NHẬT CUỐI LƯỢT ---
    # --- Cơ chế mới cho Cung Thủ: Tự động tích điểm Tập Trung ---
    # SỬA LỖI: Di chuyển logic này ra ngoài vòng lặp để nó chạy một lần cuối lượt
    if 'Cung Thủ' in player['class']:
        player['focus_points'] = player.get('focus_points', 0) + 1
        max_focus = 5 # Giới hạn tối đa 5 điểm
        player['focus_points'] = min(player['focus_points'], max_focus)
        slow_print(f"{BRIGHT_CYAN}[CƠ CHẾ] {player['name']} tập trung, nhận 1 điểm Tập Trung (Hiện có: {player['focus_points']}).{RESET}")


    # --- Cơ chế hồi Mana mỗi lượt ---
    if player.get('max_mana', 0) > 0:
        base_mana_regen_percent = 0.05 # 5%
        bonus_mana_regen_percent = player.get('mana_regen_bonus', 0) # Lấy bonus từ trang bị
        mana_regen = int(player.get('max_mana', 0) * (base_mana_regen_percent + bonus_mana_regen_percent))
        player['mana'] = clamp(player.get('mana', 0) + mana_regen, 0, player['max_mana'])
        if mana_regen > 0: # Chỉ hiển thị thông báo nếu có hồi mana
            slow_print(f"{BRIGHT_BLUE}[MANA] {player['name']} hồi phục {mana_regen} mana (Hiện có: {player['mana']}/{player['max_mana']}).{RESET}")

    time.sleep(0.5)

def summons_turn(player, monster, region):
    """Lượt tấn công của các linh thú."""
    from combat.summon_ai import choose_summon_action # Import AI mới của linh thú
    if not player.get('summons'):
        return
    for pet in player['summons']:
        _begin_turn_updates(pet, 'SUMMON')
        if pet['hp'] <= 0 or 'stun' in pet.get('status', {}):
            continue

        # AI của linh thú sẽ tự quyết định hành động và mục tiêu
        action_name = choose_summon_action(pet, player, monster)
        # Hiện tại, linh thú luôn tấn công quái vật chính
        execute_action(pet, monster, action_name, region, 'SUMMON')
        
        if 'temporary' not in pet.get('status', {}):
            pet['xp'] += 1
            from combat.combat_utils import level_up_pet # Import local để tránh lỗi
            level_up_pet(pet)
        time.sleep(0.3)

        if monster['hp'] <= 0:
            break

def monster_turn(monster, player, region):
    """Monster quyết định action và thực hiện."""
    lost_turn = _begin_turn_updates(monster, 'MONSTER')
    if monster['hp'] <= 0 or lost_turn:
        return

    # --- Xử lý hiệu ứng Taunted ---
    # Nếu quái vật bị khiêu khích, nó phải tấn công người khiêu khích
    taunted_by = None
    if 'taunted' in monster.get('status', {}):
        taunted_data = monster['status']['taunted']
        if taunted_data.get('taunter'):
            taunted_by = taunted_data['taunter']
            slow_print(f"{BRIGHT_YELLOW}[AI Quái] {monster['name']} bị khiêu khích bởi {taunted_by['name']} và buộc phải tấn công!{RESET}")


    # Sửa lỗi: Truyền hàm kiểm tra vào AI để nó có thể chọn kỹ năng thông minh hơn
    # AI sẽ chỉ chọn các kỹ năng có thể sử dụng được (đủ mana, không dính cooldown)
    action = monster_choose_action(monster, player) # Sửa lỗi: Quay lại gọi với 2 tham số
    
    # AI trả về effect_tag. Tìm kỹ năng có effect_tag đó.
    skill_to_use = next((s for s in monster.get('skills', []) if s.get('effect_tag') == action), None)

    # AI trả về effect_tag. Tìm kỹ năng có effect_tag đó.
    skill_to_use = next((s for s in monster.get('skills', []) if s.get('effect_tag') == action), None)
    action_to_execute = skill_to_use['name'] if skill_to_use else 'attack'
    effect_tag = action if action_to_execute != 'attack' else None

    is_aoe = effect_tag and 'aoe' in effect_tag
    is_self_buff = effect_tag and 'self_buff' in effect_tag

    # --- CẢI TIẾN AI: Kiểm tra lại sau khi AI quyết định ---
    # Nếu AI chọn một kỹ năng nhưng không thể sử dụng, nó sẽ tấn công thường
    if action_to_execute != 'attack' and not _is_skill_usable(monster, action_to_execute):
        slow_print(f"{BRIGHT_YELLOW}[AI] {monster['name']} định dùng {action_to_execute} nhưng không đủ tài nguyên, chuyển sang tấn công thường!{RESET}")
        action_to_execute = 'attack'
    
    if is_aoe:
        target = player
    elif is_self_buff:
        target = monster
    else:
        # Nếu bị khiêu khích, mục tiêu là người khiêu khích
        target, _ = (taunted_by, taunted_by['name']) if taunted_by else monster_choose_target(monster, player)

        if target is None:
            # HÀNH VI DỰ PHÒNG: Nếu không có mục tiêu, tìm kỹ năng tự buff và sử dụng
            self_buff_skill = next((s for s in monster.get('skills', []) if s.get('effect_tag') == 'self_buff_atk_def' and _is_skill_usable(monster, s['name'])), None)
            if self_buff_skill:
                execute_action(monster, monster, self_buff_skill['name'], region, actor_type='MONSTER')
            else:
                slow_print(f"{BRIGHT_RED}[AI Quái] {monster['name']} không tìm thấy hành động nào để thực hiện!{RESET}")
            return

    execute_action(monster, target, action_to_execute, region, actor_type='MONSTER')

    if 'combat_memory' not in player: player['combat_memory'] = {}
    # Nâng cấp combat_memory: Ghi lại cả số lần dùng và tổng sát thương
    if 'damage_dealt' not in player['combat_memory']: player['combat_memory']['damage_dealt'] = {}
    # Giả sử execute_action trả về lượng sát thương đã gây ra (cần điều chỉnh action_handler)
    # Tạm thời, chúng ta sẽ ước tính sát thương ở đây
    player['combat_memory']['damage_dealt'][action] = player['combat_memory']['damage_dealt'].get(action, 0) + monster.get('attack', 10)

    # --- Cơ chế hồi Mana mỗi lượt cho quái vật ---
    if monster.get('max_mana', 0) > 0:
        mana_regen = int(monster.get('max_mana', 0) * 0.05) # Hồi 5% mana tối đa mỗi lượt
        monster['mana'] = clamp(monster.get('mana', 0) + mana_regen, 0, monster['max_mana'])
        # Không cần hiển thị thông báo để giữ giao diện gọn gàng

    time.sleep(0.5)

def _check_and_handle_boss_phase(monster, player):
    """Kiểm tra và xử lý chuyển giai đoạn cho Boss. Trả về True nếu có sự thay đổi."""
    if not monster.get('is_boss'):
        return False

    current_phase_index = monster.get('current_phase', 0)
    phases = monster.get('phases', [])
    
    # Kiểm tra xem có giai đoạn tiếp theo không
    if current_phase_index + 1 < len(phases):
        next_phase = phases[current_phase_index + 1]
        # Nếu HP của boss thấp hơn ngưỡng của giai đoạn tiếp theo
        if monster['hp'] / monster['max_hp'] <= next_phase['threshold']:
            monster['current_phase'] += 1
            monster.update(next_phase) # Cập nhật chỉ số của boss
            # Không hồi đầy máu, chỉ cộng thêm máu của giai đoạn mới
            monster['hp'] += next_phase['max_hp']
            monster['max_hp'] += next_phase['max_hp']
            
            slow_print(f"{BRIGHT_RED}*** {monster['name'].split('(')[0].strip()} gầm lên và bước vào Giai đoạn {monster['current_phase'] + 1}! ***{RESET}")
            
            # Kích hoạt kỹ năng giai đoạn nếu có
            if 'phase_skill' in next_phase:
                skill = next_phase['phase_skill']
                slow_print(f"{BRIGHT_MAGENTA}[KỸ NĂNG GIAI ĐOẠN] {skill['name']}: {skill['desc']}{RESET}")
                # (Logic áp dụng hiệu ứng môi trường sẽ cần được thêm vào đây hoặc trong process_status_effects)
            return True # Đã chuyển giai đoạn
    return False

def check_battle_end(player, monster):
    """Kiểm tra xem trận đấu đã kết thúc chưa và trả về người chiến thắng."""
    # Xử lý Hồi Sinh Vĩnh Cửu (passive)
    if player['hp'] <= 0 and 'revive_unlimited' in player.get('status', {}):
        if roll_chance(0.3): # 30% cơ hội hồi sinh
            revive_hp = int(player['max_hp'] * 0.4)
            player['hp'] = revive_hp
            slow_print(f"{BRIGHT_MAGENTA}[PASSIVE] {player['name']} được Hồi Sinh Vĩnh Cửu, trở lại với {revive_hp} HP!{RESET}")
            return None # Player revived, battle continues
    
    # Xử lý Giao Ước Bất Diệt (hồi sinh linh thú)
    if player.get('summons'):
        # SỬA LỖI: Kiểm tra kỹ năng Giao Ước Bất Diệt
        has_pact = any(s.get('name') == 'Giao Ước Bất Diệt' for s in player.get('skills', []))
        if has_pact:
            for pet in player['summons']:
                if pet['hp'] <= 0 and 'revived_this_turn' not in pet: # Đảm bảo không hồi sinh liên tục trong 1 lượt
                    if roll_chance(0.25): # 25% cơ hội hồi sinh
                        revive_hp = int(pet['max_hp'] * 0.3)
                        pet['hp'] = revive_hp
                        pet['revived_this_turn'] = True # Đánh dấu đã hồi sinh
                        slow_print(f"{BRIGHT_MAGENTA}[HUYẾT THỐNG] Giao Ước Bất Diệt đã hồi sinh {pet['name']} với {revive_hp} HP!{RESET}")


    if player['hp'] <= 0:
        return 'monster'

    if monster['hp'] <= 0:
        return 'player'
    return None

def end_of_turn_cleanup(player, monster):
    """Dọn dẹp các đơn vị đã chết vào cuối lượt."""
    if monster.get('summons'):
        monster['summons'] = [m for m in monster['summons'] if m['hp'] > 0]
    if player.get('summons'):
        player['summons'] = [pet for pet in player.get('summons', []) if pet['hp'] > 0]
        # Xóa cờ hồi sinh để có thể hồi sinh lại ở lượt sau
        for pet in player['summons']:
            if 'revived_this_turn' in pet:
                del pet['revived_this_turn']

def battle(player, monster, region, loot_callback=None):
    """Combat turn-by-turn, phân biệt player và quái"""

    # Hiển thị lời thì thầm của quái vật
    if monster.get('whisper'):
        slow_print(f"\n{ITALIC}{BRIGHT_RED}\"{monster['whisper']}\"{RESET}")
        time.sleep(1)

    slow_print(f"\n--- Trận đấu bắt đầu: {player['name']} vs {monster['name']} ---")
    turn = 1
    winner = None

    while not winner:
        # --- Giai đoạn 1: Bắt đầu lượt ---
        display_hp_bars(player, monster, turn)

        # --- Giai đoạn 2: Hành động ---
        # Lượt của Player
        player_turn(player, monster, region)
        _check_and_handle_boss_phase(monster, player)
        winner = check_battle_end(player, monster)
        if winner:
            break

        # Lượt của các linh thú (nếu có)
        summons_turn(player, monster, region)
        _check_and_handle_boss_phase(monster, player)
        winner = check_battle_end(player, monster)
        if winner:
            break

        # Lượt của Monster
        monster_turn(monster, player, region)
        _check_and_handle_boss_phase(monster, player)
        winner = check_battle_end(player, monster)
        if winner:
            break

        # --- Giai đoạn 3: Kết thúc lượt ---
        end_of_turn_cleanup(player, monster)
        turn += 1

    # --- Xử lý kết thúc trận đấu ---
    if winner == 'player':
        slow_print(f"{BRIGHT_GREEN}[VICTORY] {monster['name']} đã bị hạ!{RESET}")

        # --- Thưởng Vàng ---
        gold_reward = 0
        if monster.get('is_boss'):
            gold_reward = random.randint(200, 500)
        elif monster.get('is_elite') or 'Thợ Săn Anh Hùng' in monster.get('name', ''): # Thợ săn cũng được thưởng nhiều
            gold_reward = random.randint(50, 150)
        else:
            gold_reward = random.randint(5, 20)
        player['gold'] = player.get('gold', 0) + gold_reward
        slow_print(f"{BRIGHT_YELLOW}[LOOT] Nhận được {gold_reward} Vàng! (Tổng: {player['gold']}){RESET}")

        if loot_callback:
            # --- Logic Rơi Nhiều Vật Phẩm ---
            num_drops = 0 # Khởi tạo số lượng rơi là 0, sau đó cộng thêm dựa trên loại quái vật
            if monster.get('is_boss'):
                num_drops = random.randint(2, 3) # Boss giờ đây rơi 2-3 món
                slow_print(f"{BRIGHT_YELLOW}Boss đã bị hạ, một kho báu rơi ra!{RESET}")
            elif monster.get('is_elite'):
                num_drops = 2 # Quái tinh anh luôn rơi 2 món
                if roll_chance(0.20): # 20% cơ hội rơi thêm món thứ 3
                    num_drops += 1
            else: # Quái vật thông thường
                num_drops = 1 # Luôn rơi 1 món
                if roll_chance(0.30): # 30% cơ hội rơi thêm món thứ 2
                    num_drops += 1

            for i in range(num_drops):
                # Quái vật hiếm/boss đảm bảo rơi đồ tốt hơn
                if 'Thợ Săn Anh Hùng' in monster.get('name', ''):
                    min_rarity = 'rare' # Thợ săn luôn rơi ít nhất đồ hiếm
                else:
                    min_rarity = 'rare' if monster.get('is_elite') or monster.get('is_boss') else 'common'
                loot_item = get_random_loot(player, min_rarity)
                if loot_item is None:
                    slow_print(f"  -> Không tìm thấy vật phẩm nào.{RESET}")
                    continue # Bỏ qua nếu không có vật phẩm nào
                loot_callback(player, monster, loot_item)
                time.sleep(0.5) # Thêm độ trễ nhỏ giữa các lần nhặt đồ

    elif winner == 'monster':
        slow_print(f"{BRIGHT_RED}[DEFEAT] {player['name']} đã bị hạ!{RESET}")
    
    return winner # Trả về kết quả trận đấu
