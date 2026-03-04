# d:\testSomething\combat\summon_ai.py

import random
from utils.display import slow_print, BRIGHT_CYAN, RESET

def _bear_ai(summon, player, monster):
    """AI cho Gấu Tinh Linh - Ưu tiên bảo vệ."""
    taunt_skill = next((s for s in summon.get('skills', []) if s.get('name') == 'Khiêu Khích'), None)
    
    # Nếu chủ nhân máu dưới 60%, hoặc có đồng đội khác máu thấp, ưu tiên khiêu khích
    is_player_low = player['hp'] / player['max_hp'] < 0.6
    other_summons = [s for s in player.get('summons', []) if s is not summon and s['hp'] > 0]
    is_ally_low = any(s['hp'] / s['max_hp'] < 0.5 for s in other_summons)

    if taunt_skill and (is_player_low or is_ally_low) and 'taunted' not in monster.get('status', {}):
        slow_print(f"   -> {BRIGHT_CYAN}[AI Gấu] Chủ nhân đang gặp nguy, Khiêu Khích để bảo vệ!{RESET}")
        return taunt_skill['name']
        
    return 'Cào' # Tấn công thường

def _wolf_ai(summon, player, monster):
    """AI cho Sói Tinh Linh - Ưu tiên tấn công mục tiêu bị đánh dấu."""
    speed_buff_skill = next((s for s in summon.get('skills', []) if s.get('name') == 'Tăng Tốc'), None)

    # Nếu mục tiêu bị đánh dấu bởi Roi Linh Hồn, Sói sẽ tập trung tấn công
    if 'marked_by_summoner' in monster.get('status', {}):
        slow_print(f"   -> {BRIGHT_CYAN}[AI Sói] Phát hiện mục tiêu bị đánh dấu, tập trung tấn công!{RESET}")
        return 'Cắn Xé'

    # Tự buff Tăng Tốc nếu chưa có
    if speed_buff_skill and 'atk_up' not in summon.get('status', {}):
         return speed_buff_skill['name']

    return 'Cắn Xé' # Tấn công thường

def _eagle_ai(summon, player, monster):
    """AI cho Ưng Tinh Linh - Ưu tiên kết liễu mục tiêu yếu máu."""
    dive_skill = next((s for s in summon.get('skills', []) if s.get('name') == 'Lao Tới'), None)
    
    if dive_skill and monster['hp'] / monster['max_hp'] < 0.3: # Nếu mục tiêu dưới 30% máu
        slow_print(f"   -> {BRIGHT_CYAN}[AI Ưng] Kẻ địch đang suy yếu, Lao Tới kết liễu!{RESET}")
        return dive_skill['name']

    return 'Mổ' # Tấn công thường

def choose_summon_action(summon, player, monster):
    """Hàm điều phối, gọi AI tương ứng cho từng loại linh thú."""
    summon_class = summon.get('class', '')
    if 'Bảo Hộ' in summon_class: return _bear_ai(summon, player, monster)
    if 'Xung Kích' in summon_class: return _wolf_ai(summon, player, monster)
    if 'Nhanh Nhẹn' in summon_class: return _eagle_ai(summon, player, monster)
    
    # Fallback: Nếu không có AI cụ thể, tấn công thường
    return random.choice(summon.get('skills', [{'name': 'attack'}]))['name']