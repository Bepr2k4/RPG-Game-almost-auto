# d:\testSomething\player\ai_rune_warrior.py

from data.skills import SKILLS_DICT
from utils.display import slow_print, BRIGHT_YELLOW, RESET, BRIGHT_CYAN, BRIGHT_RED

def get_rune_warrior_plan(player, enemies, action_type_filter):
    """
    Logic AI riêng cho Chiến Binh Cổ Ngữ, tập trung vào việc tích và xả Cổ Ngữ.
    """
    target = enemies[0] if enemies else None
    if not target: return None

    # --- Lấy thông tin cần thiết ---
    hp_percent = player.get('hp', 0) / player.get('max_hp', 1)
    rune_points = player.get('rune_points', 0)
    num_enemies = len(enemies)

    # --- Lấy các kỹ năng có thể sử dụng ---
    charge_skill = next((s for s in player.get('skills', []) if s.get('name') == 'Cường Hóa Cổ Ngữ'), None)
    shield_skill = next((s for s in player.get('skills', []) if s.get('name') == 'Cổ Ngữ Hấp Thụ'), None)
    release_skill = next((s for s in player.get('skills', []) if s.get('name') == 'Giải Phóng Cổ Ngữ'), None)
    burst_skill = next((s for s in player.get('skills', []) if s.get('name') == 'Bùng Nổ Cổ Ngữ'), None)
    fallback_attack = next((s for s in player.get('skills', []) if s.get('name') == 'Tốc Chiến'), {'name': 'attack'})

    # --- GIAI ĐOẠN LÊN KẾ HOẠCH (CHỈ CHẠY MỘT LẦN ĐẦU LƯỢT) ---
    if not player['ai_plan']['actions']:
        plan = []
        quick_action = None
        normal_actions = []

        # --- ƯU TIÊN HÀNH ĐỘNG ---

        # 1. Phòng thủ khẩn cấp
        if hp_percent < 0.5 and rune_points > 0 and shield_skill and shield_skill['name'] not in player.get('skill_cooldowns', {}):
            slow_print(f"   -> {BRIGHT_CYAN}[AI CỔ NGỮ] Máu thấp, ưu tiên tạo khiên!{RESET}")
            quick_action = shield_skill

        # 2. Xả Cổ Ngữ (nếu đủ điểm)
        if rune_points >= 4:
            slow_print(f"   -> {BRIGHT_RED}[AI CỔ NGỮ] Đã đủ Cổ Ngữ, chuẩn bị giải phóng sức mạnh!{RESET}")
            if num_enemies > 1 and burst_skill and burst_skill['name'] not in player.get('skill_cooldowns', {}):
                normal_actions.append(burst_skill)
            elif release_skill and release_skill['name'] not in player.get('skill_cooldowns', {}):
                normal_actions.append(release_skill)

        # 3. Tích Cổ Ngữ (nếu chưa xả)
        if not normal_actions:
            slow_print(f"   -> {BRIGHT_CYAN}[AI CỔ NGỮ] Đang tích lũy Cổ Ngữ...{RESET}")
            if not quick_action and charge_skill and charge_skill['name'] not in player.get('skill_cooldowns', {}):
                quick_action = charge_skill
            # Luôn dùng Tốc Chiến để tích điểm
            normal_actions.append(fallback_attack)

        # 4. Lấp đầy các hành động còn lại
        while len(normal_actions) < 2:
            normal_actions.append(fallback_attack)

        # Tổng hợp kế hoạch
        plan.append(quick_action)
        plan.extend(normal_actions)
        player['ai_plan']['actions'] = plan
        plan_names = [a['name'] if a else 'None' for a in plan]
        slow_print(f"   -> {BRIGHT_YELLOW}[AI CỔ NGỮ] Đã vạch ra kế hoạch cho lượt này: {plan_names}!{RESET}")

    # --- GIAI ĐOẠN THỰC THI (Logic chung, không cần sửa) ---
    if player['ai_plan']['actions']:
        for i, action in enumerate(player['ai_plan']['actions']):
            if action:
                action_type = SKILLS_DICT.get(action['name'], {}).get('action_type', 'normal')
                if action_type == action_type_filter:
                    player['ai_plan']['actions'][i] = None # Đánh dấu là đã dùng
                    return action

    return None