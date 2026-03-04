# d:\testSomething\player\ai_assassin.py

from data.skills import SKILLS_DICT
from utils.display import slow_print, BRIGHT_YELLOW, RESET

def get_assassin_plan(player, enemies, action_type_filter):
    """
    Logic AI riêng cho Sát thủ, hỗ trợ lên kế hoạch cho nhiều hành động.
    Hàm này sẽ trả về một hành động duy nhất phù hợp với `action_type_filter`
    dựa trên một kế hoạch được vạch ra ở đầu lượt.
    """
    target = enemies[0] if enemies else None
    if not target: return None

    # --- Lấy thông tin cần thiết ---
    in_stealth = 'stealth' in player.get('status', {})
    combo_points = player.get('combo_points', 0)
    target_hp_percent = target.get('hp', 0) / target.get('max_hp', 1)
    player_hp_percent = player.get('hp', 0) / player.get('max_hp', 1)

    # --- Lấy TẤT CẢ các kỹ năng, việc kiểm tra cooldown sẽ được thực hiện sau. ---
    # SỬA LỖI LOGIC: Lấy TẤT CẢ các kỹ năng trước, việc kiểm tra cooldown sẽ được thực hiện bên trong logic lên kế hoạch.
    stealth_skill = next((s for s in player.get('skills', []) if s.get('name') == 'Ẩn Thân'), None)
    assassinate_skill = next((s for s in player.get('skills', []) if s.get('name') == 'Ám Sát'), None)
    leech_skill = next((s for s in player.get('skills', []) if s.get('name') == 'Bóng Ma Hút Máu'), None)
    execute_skill = next((s for s in player.get('skills', []) if s.get('name') == 'Kết Liễu'), None)
    builder_skill = next((s for s in player.get('skills', []) if s.get('name') == 'Liên Hoàn Kích'), None)
    poison_dart_skill = next((s for s in player.get('skills', []) if s.get('name') == 'Phi Tiêu Độc'), None)

    # --- GIAI ĐOẠN LÊN KẾ HOẠCH (CHỈ CHẠY MỘT LẦN ĐẦU LƯỢT) ---
    if not player['ai_plan']['actions']:
        plan = []
        quick_action = None
        normal_actions = []

        # Lấy fallback skill ở đây để đảm bảo nó luôn có sẵn
        fallback_skill = next((s for s in player.get('skills', []) if s.get('name') == 'Tốc Chiến'), {'name': 'attack'})

        # 1. Lên kế hoạch cho Hành động Nhanh
        if stealth_skill and not in_stealth and stealth_skill['name'] not in player.get('skill_cooldowns', {}):
            quick_action = stealth_skill

        # 2. Lên kế hoạch cho 2 Hành động Thường
        temp_combo_points = combo_points + (1 if quick_action else 0)

        if quick_action and quick_action['name'] == 'Ẩn Thân':
            slow_print(f"   -> {BRIGHT_YELLOW}[AI TƯ DUY] Sẽ ở trong trạng thái tàng hình, ưu tiên đòn đánh bất ngờ.{RESET}")
            if leech_skill and leech_skill['name'] not in player.get('skill_cooldowns', {}):
                normal_actions.append(leech_skill)
            elif assassinate_skill and assassinate_skill['name'] not in player.get('skill_cooldowns', {}):
                normal_actions.append(assassinate_skill)
            else:
                normal_actions.append(builder_skill or fallback_skill)
        elif execute_skill and execute_skill['name'] not in player.get('skill_cooldowns', {}) and (temp_combo_points >= 3 or (target_hp_percent < 0.4 and temp_combo_points >= 2)):
            normal_actions.append(execute_skill)
        elif builder_skill and builder_skill['name'] not in player.get('skill_cooldowns', {}) and temp_combo_points < 4:
            normal_actions.append(builder_skill)
        elif poison_dart_skill and poison_dart_skill['name'] not in player.get('skill_cooldowns', {}) and 'poison' not in target.get('status', {}):
            normal_actions.append(poison_dart_skill)
        else:
            normal_actions.append(fallback_skill)

        if len(normal_actions) < 2:
            action1_name = normal_actions[0]['name'] if normal_actions else ''
            if action1_name in ['Kết Liễu', 'Bóng Ma Hút Máu']:
                temp_combo_points = 0
            elif action1_name == 'Liên Hoàn Kích':
                temp_combo_points += 1

            if builder_skill and builder_skill['name'] not in player.get('skill_cooldowns', {}) and temp_combo_points < 5:
                normal_actions.append(builder_skill)
            else:
                normal_actions.append(fallback_skill)

        plan.append(quick_action)
        plan.extend(normal_actions)
        player['ai_plan']['actions'] = plan
        plan_names = [a['name'] if a else 'None' for a in plan]
        slow_print(f"   -> {BRIGHT_YELLOW}[AI SÁT THỦ] Đã vạch ra kế hoạch cho lượt này: {plan_names}!{RESET}")

    # --- GIAI ĐOẠN THỰC THI ---
    if player['ai_plan']['actions']:
        for i, action in enumerate(player['ai_plan']['actions']):
            if action:
                action_type = SKILLS_DICT.get(action['name'], {}).get('action_type', 'normal')
                if action_type == action_type_filter:
                    player['ai_plan']['actions'][i] = None
                    return action

    return None