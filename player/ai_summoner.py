# d:\testSomething\player\ai_summoner.py

from data.skills import SKILLS_DICT
from utils.display import slow_print, BRIGHT_YELLOW, RESET, BRIGHT_CYAN, BRIGHT_RED

def get_summoner_plan(player, enemies, action_type_filter):
    """
    Logic AI riêng cho Triệu Hồi Sư, tập trung vào quản lý và chỉ huy linh thú.
    """
    target = enemies[0] if enemies else None
    if not target: return None

    # --- Lấy thông tin cần thiết ---
    summons = [s for s in player.get('summons', []) if s['hp'] > 0]
    dead_summons = [s for s in player.get('summons', []) if s['hp'] <= 0]
    num_summons = len(summons)
    max_summons = player.get('max_summons', 3)

    # --- Lấy các kỹ năng có thể sử dụng ---
    revive_skill = next((s for s in player.get('skills', []) if s.get('name') == 'Hồi Sinh Linh Thú'), None)
    buff_skill = next((s for s in player.get('skills', []) if s.get('name') == 'Linh Thú Cuồng Nộ'), None)
    command_skill = next((s for s in player.get('skills', []) if s.get('name') == 'Chỉ Huy Linh Thú'), None)
    heal_skill = next((s for s in player.get('skills', []) if s.get('name') == 'Liên Kết Sự Sống'), None)
    fallback_attack = next((s for s in player.get('skills', []) if s.get('name') == 'Roi Linh Hồn'), {'name': 'attack'})

    # --- GIAI ĐOẠN LÊN KẾ HOẠCH (CHỈ CHẠY MỘT LẦN ĐẦU LƯỢT) ---
    if not player['ai_plan']['actions']:
        plan = []
        quick_action = None
        normal_actions = []

        # --- ƯU TIÊN HÀNH ĐỘNG ---

        # 1. Quản lý đội hình (Hồi sinh > Triệu hồi)
        if dead_summons and revive_skill and revive_skill['name'] not in player.get('skill_cooldowns', {}):
            slow_print(f"   -> {BRIGHT_YELLOW}[AI TRIỆU HỒI SƯ] Linh thú đã gục ngã, ưu tiên Hồi Sinh!{RESET}")
            normal_actions.append(revive_skill)
        
        # 2. Hỗ trợ (Hồi máu > Buff)
        is_ally_hurt = any(s['hp'] / s['max_hp'] < 0.6 for s in summons)
        if is_ally_hurt and heal_skill and heal_skill['name'] not in player.get('skill_cooldowns', {}):
            slow_print(f"   -> {BRIGHT_YELLOW}[AI TRIỆU HỒI SƯ] Linh thú bị thương, sử dụng Liên Kết Sự Sống!{RESET}")
            normal_actions.append(heal_skill)
        
        if buff_skill and buff_skill['name'] not in player.get('skill_cooldowns', {}):
            quick_action = buff_skill

        # 3. Tấn công & Chỉ huy
        if command_skill and command_skill['name'] not in player.get('skill_cooldowns', {}):
            quick_action = command_skill # Ưu tiên ra lệnh hơn là buff

        # Lấp đầy các hành động còn lại bằng Roi Linh Hồn để đánh dấu mục tiêu
        while len(normal_actions) < 2:
            normal_actions.append(fallback_attack)

        # Tổng hợp kế hoạch
        plan.append(quick_action)
        plan.extend(normal_actions)
        player['ai_plan']['actions'] = plan
        plan_names = [a['name'] if a else 'None' for a in plan]
        slow_print(f"   -> {BRIGHT_YELLOW}[AI TRIỆU HỒI SƯ] Đã vạch ra kế hoạch cho lượt này: {plan_names}!{RESET}")

    # --- GIAI ĐOẠN THỰC THI (Logic chung, không cần sửa) ---
    if player['ai_plan']['actions']:
        for i, action in enumerate(player['ai_plan']['actions']):
            if action:
                action_type = SKILLS_DICT.get(action['name'], {}).get('action_type', 'normal')
                if action_type == action_type_filter:
                    player['ai_plan']['actions'][i] = None # Đánh dấu là đã dùng
                    return action

    return None