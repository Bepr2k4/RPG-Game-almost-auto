from combat.combat_utils import create_minion
from combat.status_effects import apply_status_effect
from utils.helper import clamp
from utils.display import slow_print, BRIGHT_RED, RESET

def _handle_skill_summon_minion(actor, target, dmg, details):
    # note: Xử lý kỹ năng Triệu Hồi Đệ Tử của quái vật, tạo ra đệ tử và áp dụng hiệu ứng nếu cần.
    action, prefix, color = details['action'], details['prefix'], details['color']
    
    # logic: Giới hạn số lượng đệ tử mà quái vật có thể triệu hồi để tránh spam và cân bằng trò chơi.
    max_minions = 2
    if len(actor.get('summons', [])) < max_minions:
        new_minion = create_minion(actor)
        if 'summons' not in actor:
            actor['summons'] = []
        actor['summons'].append(new_minion)
        # logic: Nếu quái vật là "Boss Triệu Hồi Tinh Anh", áp dụng buff cường hóa cho đệ tử.
        if action == 'Boss Triệu Hồi Tinh Anh':
            apply_status_effect(new_minion, 'empowered', 99, owner=actor, actor_type='MONSTER')
            slow_print(f"   -> {BRIGHT_RED}{new_minion['name']} được cường hóa bởi chủ nhân!{RESET}")
        slow_print(f"{prefix} {BRIGHT_RED}{actor['name']} triệu hồi {new_minion['name']} tham chiến!{RESET}")
    else:
        slow_print(f"{prefix} {BRIGHT_RED}{actor['name']} cố gắng triệu hồi nhưng đã đạt giới hạn!{RESET}")

def _handle_minion_attack(actor, target, dmg, details):
    # note: Xử lý đòn tấn công của đệ tử lên mục tiêu.
    prefix = f"{BRIGHT_RED}[MINION]{RESET}"
    color = BRIGHT_RED
    # logic: Sát thương của đệ tử được tính dựa trên chỉ số tấn công của chính nó.
    minion_dmg = actor.get('attack', 5)
    target['hp'] = clamp(target['hp'] - minion_dmg, 0, target['max_hp'])
    slow_print(f"{prefix} {color}{actor['name']} tấn công, gây {minion_dmg} sát thương cho {target['name']}! ({target['hp']}/{target['max_hp']} HP){RESET}")