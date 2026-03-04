# d:\testSomething\player\ai_cleric.py

from data.skills import SKILLS_DICT
from utils.display import slow_print, BRIGHT_YELLOW, RESET, BRIGHT_CYAN, BRIGHT_RED

def get_cleric_plan(player, enemies, action_type_filter):
    """
    Logic AI riêng cho Mục Sư, cân bằng giữa hồi máu, buff và tấn công.
    """
    target = enemies[0] if enemies else None
    if not target: return None

    # --- Lấy thông tin cần thiết ---
    hp_percent = player.get('hp', 0) / player.get('max_hp', 1)
    faith = player.get('faith', 0)
    allies = [player] + player.get('summons', [])
    lowest_ally_hp_percent = min(ally['hp'] / ally['max_hp'] for ally in allies) if allies else 1.0

    # --- Lấy các kỹ năng có thể sử dụng ---
    heal_skill = next((s for s in player.get('skills', []) if s.get('name') == 'Chữa Lành'), None)
    ultimate_heal_skill = next((s for s in player.get('skills', []) if s.get('name') == 'Can Thiệp Thánh Thần'), None)
    smite_skill = next((s for s in player.get('skills', []) if s.get('name') == 'Thánh Quang Trừng Phạt'), None)
    judgment_skill = next((s for s in player.get('skills', []) if s.get('name') == 'Thánh Quang Phán Xét'), None)
    shield_skill = next((s for s in player.get('skills', []) if s.get('name') == 'Khiên Ánh Sáng'), None)
    fallback_attack = {'name': 'attack'}

    # --- GIAI ĐOẠN LÊN KẾ HOẠCH (CHỈ CHẠY MỘT LẦN ĐẦU LƯỢT) ---
    if not player['ai_plan']['actions']:
        plan = []
        quick_action = None
        normal_actions = []

        # --- ƯU TIÊN HÀNH ĐỘNG ---

        # 1. Hồi máu khẩn cấp (Ưu tiên tuyệt đối)
        if hp_percent < 0.3 and ultimate_heal_skill and faith >= SKILLS_DICT.get('Can Thiệp Thánh Thần', {}).get('consumes', {}).get('cost', 50) and ultimate_heal_skill['name'] not in player.get('skill_cooldowns', {}):
            slow_print(f"   -> {BRIGHT_RED}[AI MỤC SƯ] Tình thế nguy cấp, sử dụng Can Thiệp Thánh Thần!{RESET}")
            normal_actions.append(ultimate_heal_skill)
        elif lowest_ally_hp_percent < 0.6 and heal_skill and heal_skill['name'] not in player.get('skill_cooldowns', {}):
            slow_print(f"   -> {BRIGHT_YELLOW}[AI MỤC SƯ] Đồng minh đang bị thương, ưu tiên Chữa Lành!{RESET}")
            normal_actions.append(heal_skill)
        
        # 2. Hành động nhanh: Buff khiên nếu an toàn
        if shield_skill and shield_skill['name'] not in player.get('skill_cooldowns', {}):
             quick_action = shield_skill

        # 3. Tấn công (nếu không phải hồi máu)
        if not normal_actions:
            slow_print(f"   -> {BRIGHT_CYAN}[AI MỤC SƯ] Tình hình ổn định, chuyển sang tấn công!{RESET}")
            # Ưu tiên kỹ năng tấn công mạnh hơn nếu có
            if smite_skill and smite_skill['name'] not in player.get('skill_cooldowns', {}):
                normal_actions.append(smite_skill)
            if judgment_skill and judgment_skill['name'] not in player.get('skill_cooldowns', {}) and len(normal_actions) < 2:
                normal_actions.append(judgment_skill)

        # 4. Lấp đầy các hành động còn lại bằng đòn đánh thường
        while len(normal_actions) < 2:
            normal_actions.append(fallback_attack)

        # Tổng hợp kế hoạch
        plan.append(quick_action)
        plan.extend(normal_actions)
        player['ai_plan']['actions'] = plan
        plan_names = [a['name'] if a else 'None' for a in plan]
        slow_print(f"   -> {BRIGHT_YELLOW}[AI MỤC SƯ] Đã vạch ra kế hoạch cho lượt này: {plan_names}!{RESET}")

    # --- GIAI ĐOẠN THỰC THI (Logic chung, không cần sửa) ---
    if player['ai_plan']['actions']:
        for i, action in enumerate(player['ai_plan']['actions']):
            if action:
                action_type = SKILLS_DICT.get(action['name'], {}).get('action_type', 'normal')
                if action_type == action_type_filter:
                    player['ai_plan']['actions'][i] = None # Đánh dấu là đã dùng
                    return action

    return None