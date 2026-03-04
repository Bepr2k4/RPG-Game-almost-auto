from combat.status_effects import apply_status_effect
from utils.display import slow_print, BRIGHT_GREEN, RESET, BRIGHT_YELLOW, BRIGHT_RED


def _handle_action_use_heal_potion(actor, target, dmg, details):
    # note: Xử lý hành động sử dụng bình máu, hồi phục một lượng HP nhất định cho người chơi.
    if actor.get('potions', 0) > 0:
        actor['potions'] -= 1
        heal_amount = int(actor['max_hp'] * 0.3)
        actor['hp'] = min(actor['hp'] + heal_amount, actor['max_hp'])
        slow_print(f"{details['prefix']} {BRIGHT_GREEN}{actor['name']} uống một bình máu, hồi phục {heal_amount} HP!{RESET}")
    else:
        slow_print(f"{details['prefix']} {actor['name']} không còn bình máu!{RESET}")

def _handle_action_use_mana_potion(actor, target, dmg, details):
    # note: Xử lý hành động sử dụng bình mana, hồi phục một lượng MP nhất định cho người chơi.
    if actor.get('consumables', {}).get('use_mana_potion', 0) > 0:
        actor['consumables']['use_mana_potion'] -= 1
        mana_amount = int(actor['max_mana'] * 0.3)
        actor['mana'] = min(actor.get('mana', 0) + mana_amount, actor['max_mana'])
        slow_print(f"{details['prefix']} {BRIGHT_GREEN}{actor['name']} uống một bình mana, hồi phục {mana_amount} MP!{RESET}")
    else:
        slow_print(f"{details['prefix']} {actor['name']} không còn bình mana!{RESET}")

def _handle_action_exp_boost(actor, target, dmg, details):
    # note: Xử lý hành động sử dụng Tinh Chất Kinh Nghiệm, áp dụng hiệu ứng tăng EXP tạm thời cho người chơi.
    slow_print(f"{details['prefix']} {BRIGHT_YELLOW}{actor['name']} hấp thụ Tinh Chất Kinh Nghiệm!{RESET}")
    apply_status_effect(actor, 'exp_boost', 5, owner=actor, actor_type='PLAYER', custom_data={'value': 0.2})

def _handle_action_increase_attack(actor, target, dmg, details):
    # note: Xử lý hành động tăng tấn công, áp dụng hiệu ứng tăng chỉ số tấn công tạm thời cho người chơi.
    apply_status_effect(actor, 'atk_up', 3, owner=actor, actor_type='PLAYER')

def _handle_action_increase_defense(actor, target, dmg, details):
    # note: Xử lý hành động tăng phòng thủ, áp dụng hiệu ứng tăng chỉ số phòng thủ tạm thời cho người chơi.
    apply_status_effect(actor, 'def_up', 3, owner=actor, actor_type='PLAYER')

def _handle_action_stun_enemy(actor, target, dmg, details):
    # note: Xử lý hành động gây choáng kẻ địch, áp dụng hiệu ứng choáng lên mục tiêu.
    slow_print(f"{details['prefix']} {actor['name']} ném Lựu Đạn Choáng về phía {target['name']}!")
    apply_status_effect(target, 'stun', 1, owner=actor, actor_type='PLAYER')

def _handle_action_flee(actor, target, dmg, details):
    # note: Xử lý hành động bỏ chạy khỏi trận đấu, tuy nhiên logic thực tế sẽ được xử lý trong vòng lặp trận đấu.
    slow_print(f"{details['prefix']} {actor['name']} cố gắng bỏ chạy khỏi trận đấu!")