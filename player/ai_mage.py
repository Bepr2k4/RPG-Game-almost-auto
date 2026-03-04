# d:\testSomething\player\ai_mage.py

from data.skills import SKILLS_DICT
from utils.display import slow_print, BRIGHT_YELLOW, RESET, BRIGHT_CYAN

def get_mage_plan(player, enemies, action_type_filter):
    """
    Logic AI riêng cho Pháp sư, hỗ trợ lên kế hoạch cho nhiều hành động.
    Hàm này sẽ trả về một hành động duy nhất phù hợp với `action_type_filter`
    dựa trên một kế hoạch được vạch ra ở đầu lượt.
    """
    target = enemies[0] if enemies else None
    if not target: return None

    # --- Lấy thông tin cần thiết ---
    mana = player.get('mana', 0)
    hp_percent = player.get('hp', 0) / player.get('max_hp', 1)
    num_enemies = len(enemies)
    elemental_stacks = player.get('elemental_stacks', 0)

    # --- Lấy TẤT CẢ các kỹ năng có thể sử dụng ---
    energy_focus_skill = next((s for s in player.get('skills', []) if s.get('name') == 'Tụ Năng Lượng'), None)
    fireball_skill = next((s for s in player.get('skills', []) if s.get('name') == 'Cầu Lửa'), None)
    frostbolt_skill = next((s for s in player.get('skills', []) if s.get('name') == 'Băng Giá'), None)
    shield_skill = next((s for s in player.get('skills', []) if s.get('name') == 'Khiên Năng Lượng'), None)
    fallback_skill = {'name': 'Tia Năng Lượng'}

    # --- GIAI ĐOẠN LÊN KẾ HOẠCH (CHỈ CHẠY MỘT LẦN ĐẦU LƯỢT) ---
    if not player['ai_plan']['actions']:
        plan = []
        quick_action = None
        normal_actions = []

        # Kế hoạch 1: Phòng thủ khẩn cấp
        if hp_percent < 0.5 and shield_skill and shield_skill['name'] not in player.get('skill_cooldowns', {}) and mana >= SKILLS_DICT.get('Khiên Năng Lượng', {}).get('cost', 0):
            slow_print(f"   -> {BRIGHT_CYAN}[AI PHÁP SƯ] Máu thấp, ưu tiên tạo Khiên Năng Lượng!{RESET}")
            quick_action = shield_skill
            # Sau khi tạo khiên, sẽ tấn công tiết kiệm
            normal_actions = [fallback_skill, fallback_skill]
        else:
            # Kế hoạch 2: Tích Tích Nguyên Tố để Bùng Nổ
            slow_print(f"   -> {BRIGHT_CYAN}[AI PHÁP SƯ] Lên kế hoạch tích tụ năng lượng nguyên tố!{RESET}")
            
            # Ưu tiên Tụ Năng Lượng để khuếch đại đòn đánh tích điểm
            if energy_focus_skill and energy_focus_skill['name'] not in player.get('skill_cooldowns', {}) and mana >= SKILLS_DICT.get('Tụ Năng Lượng', {}).get('cost', 0):
                quick_action = energy_focus_skill

            # Lấp đầy 2 hành động thường bằng các kỹ năng nguyên tố để tích điểm
            fireball_cost = SKILLS_DICT.get('Cầu Lửa', {}).get('cost', 0)
            frostbolt_cost = SKILLS_DICT.get('Băng Giá', {}).get('cost', 0)

            # Luân phiên sử dụng để tránh nhàm chán
            if fireball_skill and mana >= fireball_cost:
                normal_actions.append(fireball_skill)
            if frostbolt_skill and mana >= frostbolt_cost and len(normal_actions) < 2:
                normal_actions.append(frostbolt_skill)
            
            # Nếu vẫn còn thiếu, lấp đầy bằng Cầu Lửa (nếu có thể) hoặc đánh thường
            while len(normal_actions) < 2:
                if fireball_skill and mana >= fireball_cost:
                    normal_actions.append(fireball_skill)
                else:
                    normal_actions.append(fallback_skill)

        # Tổng hợp kế hoạch
        plan.append(quick_action)
        plan.extend(normal_actions)
        player['ai_plan']['actions'] = plan
        plan_names = [a['name'] if a else 'None' for a in plan]
        slow_print(f"   -> {BRIGHT_YELLOW}[AI PHÁP SƯ] Đã vạch ra kế hoạch cho lượt này: {plan_names}!{RESET}")

    # --- GIAI ĐOẠN THỰC THI ---
    # Logic này giống hệt của Chiến binh, tìm và trả về hành động phù hợp
    if player['ai_plan']['actions']:
        for i, action in enumerate(player['ai_plan']['actions']):
            if action:
                action_type = SKILLS_DICT.get(action['name'], {}).get('action_type', 'normal')
                if action_type == action_type_filter:
                    player['ai_plan']['actions'][i] = None # Đánh dấu là đã dùng
                    return action

    return None