# d:\testSomething\combat\action_handlers\summon.py

import random
from data.skills import SKILLS_DICT
from utils.helper import clamp
from utils.display import slow_print, BRIGHT_RED, BRIGHT_CYAN, RESET
from combat.status_effects import apply_status_effect, process_status_effects
from combat.combat_utils import create_new_summon, create_spirit, create_phantasm

def _handle_skill_khieng_nang_luong(actor, target, dmg, details):
    action = details['action']
    def_buff = int(actor['base_defense'] * 0.5)
    # Sử dụng apply_status_effect để áp dụng buff
    apply_status_effect(actor, 'def_up', 3, owner=actor, actor_type='SUMMON', custom_data={'value': 0.5}) # Tăng 50% def
    slow_print(f"{BRIGHT_CYAN}[SUMMON]{RESET} {BRIGHT_CYAN}{actor['name']} dùng {action}, tăng phòng thủ!{RESET}")

def _handle_skill_ne_tranh_hoan_hao(actor, target, dmg, details):
    action = details['action']
    # Sử dụng apply_status_effect để áp dụng buff
    apply_status_effect(actor, 'evasion_boost', 3, owner=actor, actor_type='SUMMON', custom_data={'value': 0.3}) # Tăng 30% né tránh
    slow_print(f"{BRIGHT_CYAN}[SUMMON]{RESET} {BRIGHT_CYAN}{actor['name']} dùng {action}, tăng mạnh né tránh!{RESET}")

def _handle_skill_tan_cong_phep_thuat(actor, target, dmg, details):
    # --- TÍNH TOÁN SÁT THƯƠNG TỔNG HỢP ---
    skill_power = SKILLS_DICT.get(details['action'], {}).get('power', 1.2)
    final_dmg = int(dmg * skill_power)
    target['hp'] = clamp(target['hp'] - final_dmg, 0, target['max_hp'])
    slow_print(f"{BRIGHT_CYAN}[SPIRIT]{RESET} {BRIGHT_CYAN}{actor['name']} bắn một luồng năng lượng, gây {final_dmg} sát thương!{RESET}")

def _handle_skill_mo(actor, target, dmg, details):
    """Xử lý kỹ năng Mổ của Ưng Tinh Linh, có khả năng bỏ qua phòng thủ."""
    action, prefix, color = details['action'], details['prefix'], details['color']
    final_dmg = int(actor['attack'] * 1.1) # Sát thương cơ bản
    if roll_chance(0.25): # 25% cơ hội bỏ qua phòng thủ
        slow_print(f"{prefix} {color}{actor['name']} dùng {action} và mổ vào điểm yếu, bỏ qua phòng thủ!{RESET}")
    else:
        final_dmg = max(1, final_dmg - target.get('defense', 0))
    target['hp'] = clamp(target['hp'] - final_dmg, 0, target['max_hp'])
    slow_print(f"{prefix} {color}{actor['name']} dùng {action}, gây {final_dmg} sát thương cho {target['name']}!{RESET}")

def _handle_skill_trieu_hoi_linh_thu(actor, target, dmg, details):
    action, prefix, color = details['action'], details['prefix'], details['color']
    if len(actor.get('summons', [])) < actor.get('max_summons', 3):
        # --- Logic AI chọn linh thú để triệu hồi ---
        # AI sẽ ưu tiên triệu hồi tanker nếu chưa có, sau đó là damager.
        has_tanker = any(p.get('pet_type') == 'Bảo Hộ' for p in actor.get('summons', []))
        
        if not has_tanker:
            pet_to_summon = 'Bảo Hộ'
        else:
            pet_to_summon = random.choice(['Xung Kích', 'Nhanh Nhẹn'])

        # Kiểm tra xem linh thú loại này đã được triệu hồi chưa
        if not any(p.get('pet_type') == pet_to_summon for p in actor.get('summons', [])):
            new_pet = create_new_summon(actor, pet_to_summon)
            actor['summons'].append(new_pet)
            slow_print(f"{prefix} {color}{actor['name']} triệu hồi một {new_pet['name']}! ({len(actor['summons'])}/3 linh thú){RESET}")
        else:
            slow_print(f"{prefix} {color}{actor['name']} cố gắng triệu hồi nhưng linh thú loại đó đã có trên sân!{RESET}")
    else:
        slow_print(f"{prefix} {color}{actor['name']} cố gắng triệu hồi nhưng đã đạt giới hạn!{RESET}")

def _handle_skill_trieu_hoi_ao_anh(actor, target, dmg, details):
    """Xử lý kỹ năng Triệu Hồi Ảo Ảnh."""
    prefix, color = details['prefix'], details['color']
    # Giới hạn chỉ có 1 Ảo Ảnh mỗi lần
    if any(p.get('name') == 'Ảo Ảnh' for p in actor.get('summons', [])):
        slow_print(f"{prefix} {color}{actor['name']} đã có một Ảo Ảnh trên sân!{RESET}")
    elif len(actor.get('summons', [])) < actor.get('max_summons', 3):
        new_phantasm = create_phantasm(actor)
        actor['summons'].append(new_phantasm)
        slow_print(f"{prefix} {color}{actor['name']} tạo ra một {new_phantasm['name']} mờ ảo để đánh lạc hướng!{RESET}")
    else:
        slow_print(f"{prefix} {color}{actor['name']} cố gắng tạo ảo ảnh nhưng đã đạt giới hạn triệu hồi!{RESET}")