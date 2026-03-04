# d:\testSomething\combat\action_handlers\player_class\cleric.py
import random
from combat.status_effects import apply_status_effect
from utils.display import slow_print, BRIGHT_GREEN, BRIGHT_CYAN, RESET, BRIGHT_YELLOW, BRIGHT_MAGENTA
from data.skills import SKILLS_DICT # Import để lấy thông tin skill
from utils.helper import clamp, roll_chance
from combat.combat_utils import _handle_resource_consumption # Import hàm chung từ vị trí mới
from combat.combat_utils import _apply_skill_upgrades # Import hàm mới



def _handle_healing_skill(actor, target, dmg, details):
    action, prefix, color, skill_level = details['action'], details['prefix'], details['color'], details['skill_level']

    # --- Cơ chế Niềm Tin (Tích hợp Divinity) ---
    base_faith_gain = SKILLS_DICT.get(action, {}).get('generates', {}).get('value', 0)
    divinity_bonus = actor.get('divinity', 1.0)
    faith_gain = int(base_faith_gain * divinity_bonus)
    old_faith = actor.get('faith', 0)
    actor['faith'] = clamp(old_faith + faith_gain, 0, 100)
    if faith_gain > 0 and actor['faith'] > old_faith: # Chỉ thông báo nếu Niềm Tin thực sự tăng
        slow_print(f"   -> {BRIGHT_YELLOW}{actor['name']} tích tụ {faith_gain} Niềm Tin từ Chữa Lành! (Tổng: {actor['faith']}){RESET}")
    
    if 'healing_block' in actor.get('status', {}):
        slow_print(f"{prefix} {color}{actor['name']} cố gắng {action} nhưng đang bị chặn hồi máu!{RESET}")
        return # Dừng lại nếu bị chặn hồi máu

    slow_print(f"{prefix} {color}{actor['name']} tung {action}, một luồng ánh sáng thánh thiện lan tỏa!{RESET}")
    
    # --- CẢI TIẾN: Tích hợp "Thần tính" vào khả năng hồi máu ---
    divinity_multiplier = actor.get('divinity', 1.0)
    base_heal = actor['healing_power'] + actor['level'] * 2 + skill_level * 5
    heal_amount = int(base_heal * divinity_multiplier)
    # Hồi máu cho bản thân người chơi
    actor['hp'] = clamp(actor['hp'] + heal_amount, 0, actor['max_hp'])
    slow_print(f"  -> {BRIGHT_CYAN}{actor['name']}{RESET} được hồi {BRIGHT_GREEN}✨ {heal_amount}{RESET} HP! ({int(actor['hp'])}/{int(actor['max_hp'])} HP)")
    
    # Cập nhật stats_snapshot cho thử thách
    if 'stats_snapshot' not in actor: actor['stats_snapshot'] = {}
    actor['stats_snapshot']['total_healing_done'] = actor['stats_snapshot'].get('total_healing_done', 0) + heal_amount

    # Hồi máu cho tất cả các linh thú/đệ tử (summons)
    for summon in actor.get('summons', []):
        summon['hp'] = clamp(summon['hp'] + heal_amount, 0, summon['max_hp'])
        slow_print(f"  -> {BRIGHT_CYAN}{summon['name']}{RESET} được hồi {BRIGHT_GREEN}✨ {heal_amount}{RESET} HP! ({int(summon['hp'])}/{int(summon['max_hp'])} HP)")

def _handle_skill_can_thiep_thanh_than(actor, target, dmg, details):
    """Xử lý kỹ năng Can Thiệp Thánh Thần, tiêu thụ Niềm Tin."""
    action, prefix, color, skill_level = details['action'], details['prefix'], details['color'], details['skill_level']
    skill_data = SKILLS_DICT.get(action, {}) # Lấy dữ liệu kỹ năng

    # --- Xử lý tiêu thụ Faith ---
    if _handle_resource_consumption(actor, skill_data, details):
        return # Dừng lại nếu không đủ Faith
    else:

        heal_amount = int(actor['max_hp'] * skill_data.get('power', 0.8)) # Hồi 80% máu tối đa
        actor['hp'] = clamp(actor['hp'] + heal_amount, 0, actor['max_hp'])
        slow_print(f"  -> Một luồng ánh sáng chói lòa hồi {BRIGHT_GREEN}✨ {heal_amount}{RESET} HP! ({int(actor['hp'])}/{int(actor['max_hp'])} HP)")

        # Cập nhật stats_snapshot cho thử thách
        if 'stats_snapshot' not in actor: actor['stats_snapshot'] = {}
        actor['stats_snapshot']['total_healing_done'] = actor['stats_snapshot'].get('total_healing_done', 0) + heal_amount

        # Thanh tẩy 1 debuff ngẫu nhiên
        debuffs = [eff for eff in actor.get('status', {}) if eff in ['bleeding', 'burn', 'poison', 'weakened', 'cursed']]
        if debuffs:
            debuff_to_cleanse = random.choice(debuffs)
            del actor['status'][debuff_to_cleanse]
            slow_print(f"  -> {BRIGHT_CYAN}Ánh sáng thánh thiện đã thanh tẩy hiệu ứng '{debuff_to_cleanse}'!{RESET}")


def _handle_skill_thanh_phat_hoi_sinh(actor, target, dmg, details):
    action, prefix, color, skill_level = details['action'], details['prefix'], details['color'], details['skill_level']
    _handle_healing_skill(actor, target, dmg, details)
    damage_from_healing = int(actor['healing_power'] * 0.8 + skill_level * 5)

    # Cập nhật stats_snapshot cho thử thách
    if 'stats_snapshot' not in actor: actor['stats_snapshot'] = {}
    actor['stats_snapshot']['total_damage_dealt'] = actor['stats_snapshot'].get('total_damage_dealt', 0) + damage_from_healing
    target['hp'] = clamp(target['hp'] - damage_from_healing, 0, target['max_hp'])
    slow_print(f"{prefix} {color}{actor['name']} tung {action}, gây {damage_from_healing} sát thương phép lên {target['name']}! ({target['hp']}/{target['max_hp']} HP){RESET}")

def _handle_skill_anh_sang_phan_xet(actor, target, dmg, details):
    """Xử lý kỹ năng Ánh Sáng Phán Xét (phiên bản cơ bản)."""
    action, prefix, color, skill_level = details['action'], details['prefix'], details['color'], details['skill_level'] # Sửa lỗi: Lấy faith_gain từ skill_data
    faith_gain = SKILLS_DICT.get(action, {}).get('generates', {}).get('value', 10) # Giả sử mặc định là 10
    actor['faith'] = min(actor.get('faith', 0) + faith_gain, 100)
    # Cập nhật stats_snapshot cho thử thách
    if 'stats_snapshot' not in actor: actor['stats_snapshot'] = {}
    actor['stats_snapshot']['faith_spent'] = actor['stats_snapshot'].get('faith_spent', 0) + faith_gain

    slow_print(f"   -> {BRIGHT_YELLOW}{actor['name']} tích tụ thêm {faith_gain} Niềm Tin từ Ánh Sáng Phán Xét! (Tổng: {actor['faith']}){RESET}")
    
    # --- TÍNH TOÁN SÁT THƯƠNG TỔNG HỢP ---
    class_stat_bonus = 1.0 + (actor.get('divinity', 1.0) - 1.0) * 0.5
    skill_power = SKILLS_DICT.get(action, {}).get('power', 1.0)
    level_bonus = (skill_level - 1) * 0.05
    final_dmg = int(dmg * class_stat_bonus * skill_power * (1 + level_bonus))

    # Hồi máu
    heal_amount = int(actor['max_hp'] * 0.10) # Hồi máu ít hơn (10%)
    actor['hp'] = clamp(actor['hp'] + heal_amount, 0, actor['max_hp'])
    target['hp'] = clamp(target['hp'] - final_dmg, 0, target['max_hp'])
    slow_print(f"{prefix} {color}{actor['name']} tung {action}, hồi {heal_amount} HP và gây {final_dmg} sát thương phép lên {target['name']}!{RESET}")

def _handle_skill_thanh_quang_dan_loi(actor, target, dmg, details):
    action, prefix, color = details['action'], details['prefix'], details['color']
    apply_status_effect(target, 'marked', 3, owner=actor, actor_type=details['actor_type'])
    if 'status' not in actor: actor['status'] = {}
    actor['status']['healing_block'] = {'turns': 3}
    slow_print(f"{prefix} {color}{actor['name']} dùng {action}, đánh dấu {target['name']} và không thể tự hồi máu!{RESET}")

def _handle_skill_ban_phuoc(actor, target, dmg, details):
    """Xử lý kỹ năng Ban Phước."""
    action, prefix, color = details['action'], details['prefix'], details['color']
    slow_print(f"{prefix} {color}{actor['name']} {action} cho toàn đội!{RESET}")
    targets_to_buff = [actor] + actor.get('summons', [])
    for t in targets_to_buff:
        apply_status_effect(t, 'blessed', 3, owner=actor) # 'blessed' là hiệu ứng mới cần được xử lý

def _handle_skill_trung_phat(actor, target, dmg, details):
    """Xử lý kỹ năng Trừng Phạt của Chiến Mục."""
    action, prefix, color, skill_level = details['action'], details['prefix'], details['color'], details['skill_level']
    # --- TÍNH TOÁN SÁT THƯƠNG TỔNG HỢP ---
    class_stat_bonus = 1.0 + (actor.get('divinity', 1.0) - 1.0) * 0.5
    skill_power = SKILLS_DICT.get(action, {}).get('power', 1.5) # Giả sử power là 1.5
    level_bonus = (skill_level - 1) * 0.05
    # Sát thương được cộng thêm từ Healing Power
    bonus_from_healing_power = actor.get('healing_power', 0) * 0.5
    final_dmg = int(dmg * class_stat_bonus * skill_power * (1 + level_bonus) + bonus_from_healing_power)

    target['hp'] = clamp(target['hp'] - final_dmg, 0, target['max_hp'])
    slow_print(f"{prefix} {BRIGHT_YELLOW}{actor['name']} giáng {action}, gây {final_dmg} sát thương thánh!{RESET}")

def _handle_skill_trung_phat_cao_cap(actor, target, dmg, details):
    """Kỹ năng Trừng Phạt nâng cao, tiêu thụ Niềm Tin để gây thêm sát thương."""
    action, prefix, color, skill_level = details['action'], details['prefix'], details['color'], details['skill_level']
    skill_data = SKILLS_DICT.get(action, {})

    # --- Xử lý tiêu thụ Faith ---
    if _handle_resource_consumption(actor, skill_data, details):
        return # Dừng lại nếu không đủ Faith, kỹ năng không được thực thi và không vào cooldown
    else:
        # --- TÍNH TOÁN SÁT THƯƠNG TỔNG HỢP ---
        class_stat_bonus = 1.0 + (actor.get('divinity', 1.0) - 1.0) * 0.5
        skill_power = skill_data.get('power', 2.0)
        level_bonus = (skill_level - 1) * 0.05
        # Sát thương được cộng thêm từ Healing Power
        bonus_from_healing_power = actor.get('healing_power', 0) * 0.8
        final_dmg = int(dmg * class_stat_bonus * skill_power * (1 + level_bonus) + bonus_from_healing_power)

        target['hp'] = clamp(target['hp'] - final_dmg, 0, target['max_hp'])
        slow_print(f"{prefix} {BRIGHT_YELLOW}{actor['name']} dồn hết Niềm Tin vào {action}, gây {final_dmg} sát thương khủng khiếp!{RESET}")

def _handle_skill_anh_sang_trung_phat(actor, target, dmg, details):
    """Xử lý kỹ năng Ánh Sáng Trừng Phạt."""
    action, prefix, color, skill_level = details['action'], details['prefix'], details['color'], details['skill_level'] # Sửa lỗi: Lấy faith_gain từ skill_data
    faith_gain = SKILLS_DICT.get(action, {}).get('generates', {}).get('value', 20) # Giả sử mặc định là 20
    actor['faith'] = min(actor.get('faith', 0) + faith_gain, 100)
    # Cập nhật stats_snapshot cho thử thách
    if 'stats_snapshot' not in actor: actor['stats_snapshot'] = {}
    actor['stats_snapshot']['faith_spent'] = actor['stats_snapshot'].get('faith_spent', 0) + faith_gain

    slow_print(f"   -> {BRIGHT_YELLOW}{actor['name']} tích tụ thêm {faith_gain} Niềm Tin từ Ánh Sáng Trừng Phạt! (Tổng: {actor['faith']}){RESET}")
    # Sát thương giờ đây sẽ được cộng thêm dựa trên 40% healing_power
    bonus_dmg_from_heal = int(actor.get('healing_power', 0) * 0.4)
    # --- TÍNH TOÁN SÁT THƯƠNG TỔNG HỢP ---
    class_stat_bonus = 1.0 + (actor.get('divinity', 1.0) - 1.0) * 0.5
    skill_power = SKILLS_DICT.get(action, {}).get('power', 1.4)
    level_bonus = (skill_level - 1) * 0.05
    
    final_dmg = max(1, int(dmg * class_stat_bonus * skill_power * (1 + level_bonus)) + bonus_dmg_from_heal)

    target['hp'] = clamp(target['hp'] - final_dmg, 0, target['max_hp'])
    slow_print(f"{prefix} {BRIGHT_YELLOW}{actor['name']} gọi xuống {action}, gây {final_dmg} sát thương thánh! ({target['hp']}/{target['max_hp']} HP){RESET}")

def _handle_skill_thanh_quang_trung_phat(actor, target, dmg, details):
    """Xử lý kỹ năng Thánh Quang Trừng Phạt."""
    action, prefix, color, skill_level = details['action'], details['prefix'], details['color'], details['skill_level']
    # --- TÍNH TOÁN SÁT THƯƠNG TỔNG HỢP ---
    class_stat_bonus = 1.0 + (actor.get('divinity', 1.0) - 1.0) * 0.5
    skill_power = SKILLS_DICT.get(action, {}).get('power', 1.4)
    level_bonus = (skill_level - 1) * 0.05
    # Sát thương được cộng thêm từ Healing Power
    bonus_from_healing_power = actor.get('healing_power', 0) * 0.4 # Giả sử cộng thêm 40%
    final_dmg = int(dmg * class_stat_bonus * skill_power * (1 + level_bonus) + bonus_from_healing_power)

    target['hp'] = clamp(target['hp'] - final_dmg, 0, target['max_hp'])
    slow_print(f"{prefix} {BRIGHT_YELLOW}{actor['name']} giáng {action}, gây {final_dmg} sát thương thánh!{RESET}")
