# d:\testSomething\player\ai_archer.py

from data.skills import SKILLS_DICT
from utils.display import slow_print, BRIGHT_YELLOW, RESET, BRIGHT_CYAN

def get_archer_plan(player, enemies, action_type_filter):
    """
    Logic AI riêng cho Cung Thủ, hỗ trợ lên kế hoạch cho nhiều hành động.
    """
    target = enemies[0] if enemies else None
    if not target: return None

    # --- Lấy thông tin cần thiết ---
    mana = player.get('mana', 0)
    hp_percent = player.get('hp', 0) / player.get('max_hp', 1)
    num_enemies = len(enemies)
    focus_points = player.get('focus_points', 0)

    # --- Lấy các kỹ năng có thể sử dụng ---
    mark_skill = next((s for s in player.get('skills', []) if s.get('name') == 'Mũi Tên Đánh Dấu'), None)
    piercing_skill = next((s for s in player.get('skills', []) if s.get('name') == 'Tên Xuyên Phá'), None)
    rain_skill = next((s for s in player.get('skills', []) if s.get('name') == 'Mưa Tên'), None)
    jump_skill = next((s for s in player.get('skills', []) if s.get('name') == 'Cú Nhảy Về Phía Sau'), None)
    fallback_skill = {'name': 'attack'}

    # --- GIAI ĐOẠN LÊN KẾ HOẠCH (CHỈ CHẠY MỘT LẦN ĐẦU LƯỢT) ---
    if not player['ai_plan']['actions']:
        plan = []
        quick_action = None
        normal_actions = []

        # Kế hoạch 1: Phòng thủ khẩn cấp
        if hp_percent < 0.4 and jump_skill and jump_skill['name'] not in player.get('skill_cooldowns', {}):
            slow_print(f"   -> {BRIGHT_CYAN}[AI CUNG THỦ] Máu thấp, ưu tiên giữ khoảng cách!{RESET}")
            quick_action = jump_skill
            # Sau khi nhảy lùi, sẽ tấn công thường để tích điểm
            normal_actions = [fallback_skill, fallback_skill]
        else:
            # Kế hoạch 2: Tích và Xả điểm Tập Trung
            # Ưu tiên đánh dấu nếu mục tiêu chưa bị đánh dấu
            if mark_skill and 'marked' not in target.get('status', {}) and mark_skill['name'] not in player.get('skill_cooldowns', {}):
                quick_action = mark_skill

            # Ưu tiên xả điểm nếu có đủ
            if focus_points >= 3:
                slow_print(f"   -> {BRIGHT_CYAN}[AI CUNG THỦ] Đã đủ điểm Tập Trung, chuẩn bị xả sát thương!{RESET}")
                if num_enemies >= 3 and rain_skill and rain_skill['name'] not in player.get('skill_cooldowns', {}):
                    normal_actions.append(rain_skill)
                elif piercing_skill and piercing_skill['name'] not in player.get('skill_cooldowns', {}):
                    normal_actions.append(piercing_skill)

            # Lấp đầy các hành động còn lại bằng đòn đánh thường để tích điểm
            while len(normal_actions) < 2:
                normal_actions.append(fallback_skill)

        # Tổng hợp kế hoạch
        plan.append(quick_action)
        plan.extend(normal_actions)
        player['ai_plan']['actions'] = plan
        plan_names = [a['name'] if a else 'None' for a in plan]
        slow_print(f"   -> {BRIGHT_YELLOW}[AI CUNG THỦ] Đã vạch ra kế hoạch cho lượt này: {plan_names}!{RESET}")

    # --- GIAI ĐOẠN THỰC THI ---
    if player['ai_plan']['actions']:
        for i, action in enumerate(player['ai_plan']['actions']):
            if action:
                action_type = SKILLS_DICT.get(action['name'], {}).get('action_type', 'normal')
                if action_type == action_type_filter:
                    player['ai_plan']['actions'][i] = None # Đánh dấu là đã dùng
                    return action

    return None