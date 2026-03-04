# d:\testSomething\player\ai_warlock.py

from data.skills import SKILLS_DICT
from utils.display import slow_print, BRIGHT_YELLOW, RESET, BRIGHT_CYAN, BRIGHT_RED

def get_warlock_plan(player, enemies, action_type_filter):
    """
    Logic AI riêng cho Nhà Nguyền Rủa, tập trung vào combo tích lũy và kích nổ 'Suy Yếu'.
    """
    target = enemies[0] if enemies else None
    if not target: return None

    # --- Lấy thông tin cần thiết ---
    hp_percent = player.get('hp', 0) / player.get('max_hp', 1)
    target_status = target.get('status', {})
    weakened_stacks = target_status.get('weakened', {}).get('stacks', 0)
    
    # Đếm số lượng debuff gây sát thương theo thời gian (DoT)
    from data.status_effects_data import STATUS_EFFECTS_DATA
    dot_debuffs_count = sum(1 for eff in target_status if STATUS_EFFECTS_DATA.get(eff, {}).get('type') == 'dot')

    # --- Lấy các kỹ năng có thể sử dụng ---
    weaken_skill = next((s for s in player.get('skills', []) if s.get('name') == 'Lời Nguyền Suy Yếu'), None)
    detonate_weaken_skill = next((s for s in player.get('skills', []) if s.get('name') == 'Kích Nổ Suy Yếu'), None)
    detonate_all_skill = next((s for s in player.get('skills', []) if s.get('name') == 'Bùng Nổ Nguyền Rủa'), None)
    bleed_skill = next((s for s in player.get('skills', []) if s.get('name') == 'Nguyền Rủa Chảy Máu'), None)
    decay_skill = next((s for s in player.get('skills', []) if s.get('name') == 'Nguyền Rủa Phân Rã'), None)
    lifesteal_skill = next((s for s in player.get('skills', []) if s.get('name') == 'Hấp Thụ Sinh Lực'), None)
    fallback_attack = next((s for s in player.get('skills', []) if s.get('name') == 'Tia Năng Lượng Hắc Ám'), {'name': 'attack'})

    # --- GIAI ĐOẠN LÊN KẾ HOẠCH (CHỈ CHẠY MỘT LẦN ĐẦU LƯỢT) ---
    if not player['ai_plan']['actions']:
        plan = []
        quick_action = None
        normal_actions = []

        # --- LOGIC LÊN KẾ HOẠCH MỚI (XÂY DỰNG KẾ HOẠCH THEO ƯU TIÊN) ---

        # 1. Ưu tiên Sinh tồn
        if hp_percent < 0.4 and lifesteal_skill and lifesteal_skill['name'] not in player.get('skill_cooldowns', {}):
            slow_print(f"   -> {BRIGHT_CYAN}[AI NHÀ NGUYỀN RỦA] Máu thấp, ưu tiên Hấp Thụ Sinh Lực!{RESET}")
            normal_actions.append(lifesteal_skill)

        # 2. Ưu tiên Kích nổ (nếu không phải sinh tồn)
        if not normal_actions: # Chỉ kích nổ nếu không phải hồi máu
            # LOGIC MỚI: Kiểm tra và thêm CẢ HAI kỹ năng kích nổ nếu có thể
            if weakened_stacks >= 2 and detonate_weaken_skill and detonate_weaken_skill['name'] not in player.get('skill_cooldowns', {}):
                slow_print(f"   -> {BRIGHT_RED}[AI NHÀ NGUYỀN RỦA] Mục tiêu đã bị Suy Yếu nặng, ưu tiên Kích Nổ!{RESET}")
                normal_actions.append(detonate_weaken_skill)
            # Sau khi kiểm tra Kích Nổ Suy Yếu, tiếp tục kiểm tra Bùng Nổ Nguyền Rủa nếu còn hành động
            if len(normal_actions) < 2 and dot_debuffs_count >= 2 and detonate_all_skill and detonate_all_skill['name'] not in player.get('skill_cooldowns', {}):
                slow_print(f"   -> {BRIGHT_RED}[AI NHÀ NGUYỀN RỦA] Mục tiêu có nhiều lời nguyền DoT, thêm Bùng Nổ vào kế hoạch!{RESET}")
                normal_actions.append(detonate_all_skill)

        # 3. Ưu tiên Thiết lập (nếu còn hành động trống)
        # Hành động nhanh
        if not quick_action and weaken_skill and weaken_skill['name'] not in player.get('skill_cooldowns', {}):
            quick_action = weaken_skill
        
        # Hành động thường
        if len(normal_actions) < 2 and bleed_skill and 'bleeding' not in target_status and bleed_skill['name'] not in player.get('skill_cooldowns', {}):
            normal_actions.append(bleed_skill)
        if len(normal_actions) < 2 and decay_skill and 'decay' not in target_status and decay_skill['name'] not in player.get('skill_cooldowns', {}):
            normal_actions.append(decay_skill)

        # 4. Lấp đầy các hành động còn lại bằng kỹ năng tấn công chính
        while len(normal_actions) < 2:
            normal_actions.append(fallback_attack)

        # Tổng hợp kế hoạch cuối cùng
        plan.append(quick_action)
        plan.extend(normal_actions)
        player['ai_plan']['actions'] = plan

        if player['ai_plan']['actions']:
            plan_names = [a['name'] if a else 'None' for a in player['ai_plan']['actions']]
            slow_print(f"   -> {BRIGHT_YELLOW}[AI NHÀ NGUYỀN RỦA] Đã vạch ra kế hoạch cho lượt này: {plan_names}!{RESET}")

    # --- GIAI ĐOẠN THỰC THI (Logic chung, không cần sửa) ---
    if player['ai_plan']['actions']:
        for i, action in enumerate(player['ai_plan']['actions']):
            if action:
                action_type = SKILLS_DICT.get(action['name'], {}).get('action_type', 'normal')
                if action_type == action_type_filter:
                    player['ai_plan']['actions'][i] = None # Đánh dấu là đã dùng
                    return action

    return None