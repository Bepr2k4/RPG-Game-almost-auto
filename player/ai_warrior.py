# d:\testSomething\player\ai_warrior.py

from data.skills import SKILLS_DICT
from utils.display import slow_print, BRIGHT_YELLOW, RESET, BRIGHT_RED

def get_warrior_plan(player, enemies, action_type_filter):
    """
    Logic AI riêng cho Chiến binh, hỗ trợ lên kế hoạch cho nhiều hành động.
    Hàm này sẽ trả về một hành động duy nhất phù hợp với `action_type_filter`
    dựa trên một kế hoạch được vạch ra ở đầu lượt.
    """
    target = enemies[0] if enemies else None
    if not target: return None

    # --- Lấy thông tin cần thiết ---
    in_berserk = 'berserk' in player.get('status', {})
    rage = player.get('rage', 0)
    hp_percent = player.get('hp', 0) / player.get('max_hp', 1)

    # --- Lấy TẤT CẢ các kỹ năng ---
    shield_bash_skill = next((s for s in player.get('skills', []) if s.get('name') == 'Khiên Kích'), None)
    defensive_stance_skill = next((s for s in player.get('skills', []) if s.get('name') == 'Tư Thế Phòng Thủ'), None)
    reckless_attack_skill = next((s for s in player.get('skills', []) if s.get('name') == 'Liều Mạng'), None)
    counter_skill = next((s for s in player.get('skills', []) if s.get('name') == 'Khiên Phản Công'), None)
    fallback_skill = {'name': 'attack'}

    # --- GIAI ĐOẠN LÊN KẾ HOẠCH (CHỈ CHẠY MỘT LẦN ĐẦU LƯỢT) ---
    if not player['ai_plan']['actions']:
        plan = []
        quick_action = None
        normal_actions = []

        # 1. Lên kế hoạch cho Hành động Nhanh
        # Nếu máu thấp và không trong trạng thái cuồng nộ, ưu tiên phòng thủ
        if not in_berserk and hp_percent < 0.6 and defensive_stance_skill and defensive_stance_skill['name'] not in player.get('skill_cooldowns', {}):
            quick_action = defensive_stance_skill

        # 2. Lên kế hoạch cho 2 Hành động Thường
        # Logic khi đang trong trạng thái CUỒNG NỘ
        if in_berserk:
            slow_print(f"   -> {BRIGHT_RED}[AI CUỒNG NỘ] Bỏ qua phòng thủ, tập trung tấn công!{RESET}")
            # Ưu tiên các kỹ năng tấn công mạnh nhất, không quan tâm đến phòng thủ
            if reckless_attack_skill and reckless_attack_skill['name'] not in player.get('skill_cooldowns', {}):
                normal_actions.append(reckless_attack_skill)
            if shield_bash_skill and shield_bash_skill['name'] not in player.get('skill_cooldowns', {}):
                normal_actions.append(shield_bash_skill)
            # Lấp đầy bằng đòn đánh thường nếu các kỹ năng trên đang hồi chiêu
            while len(normal_actions) < 2:
                normal_actions.append(fallback_skill)
        # Logic khi ở trạng thái bình thường
        else:
            # Ưu tiên dùng Liều Mạng để tích Nộ nhanh nếu máu còn nhiều
            if hp_percent > 0.7 and reckless_attack_skill and reckless_attack_skill['name'] not in player.get('skill_cooldowns', {}):
                normal_actions.append(reckless_attack_skill)
            # Dùng Khiên Kích để tiêu thụ Nộ và gây sát thương
            if rage >= 20 and shield_bash_skill and shield_bash_skill['name'] not in player.get('skill_cooldowns', {}) and len(normal_actions) < 2:
                normal_actions.append(shield_bash_skill)

            # Lấp đầy các hành động còn lại bằng đòn đánh thường để tích Nộ
            while len(normal_actions) < 2:
                normal_actions.append(fallback_skill)

        # Tổng hợp kế hoạch
        plan.append(quick_action)
        plan.extend(normal_actions)
        player['ai_plan']['actions'] = plan
        plan_names = [a['name'] if a else 'None' for a in plan]
        slow_print(f"   -> {BRIGHT_YELLOW}[AI CHIẾN BINH] Đã vạch ra kế hoạch cho lượt này: {plan_names}!{RESET}")

    # --- GIAI ĐOẠN THỰC THI ---
    if player['ai_plan']['actions']:
        for i, action in enumerate(player['ai_plan']['actions']):
            if action:
                action_type = SKILLS_DICT.get(action['name'], {}).get('action_type', 'normal')
                if action_type == action_type_filter:
                    player['ai_plan']['actions'][i] = None
                    return action

    return None