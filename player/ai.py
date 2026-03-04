"""
Module này chứa logic ra quyết định của AI trong chiến đấu.
"""
from typing import Dict, Any, Optional, List, Union
from player.ai_logic import CLASS_AI_LOGIC
from player.skills import Skill
from player.classes import get_base_class
from player.item_utils import calculate_item_score
from data.skills import SKILLS_DICT # Import SKILLS_DICT
from utils.display import slow_print, BRIGHT_CYAN, BRIGHT_YELLOW, RESET, BRIGHT_GREEN, BRIGHT_RED
from player.ai_assassin import get_assassin_plan # Import logic AI của Sát thủ
from player.ai_warrior import get_warrior_plan # Import logic AI của Chiến binh
from player.ai_mage import get_mage_plan # Import logic AI của Pháp sư
from player.ai_archer import get_archer_plan # Import logic AI của Cung Thủ
from player.ai_warlock import get_warlock_plan # Import logic AI của Nhà Nguyền Rủa
from player.ai_cleric import get_cleric_plan # Import logic AI của Mục Sư
from player.ai_summoner import get_summoner_plan # Import logic AI của Triệu Hồi Sư
from player.ai_rune_warrior import get_rune_warrior_plan # Import logic AI của Chiến Binh Cổ Ngữ


def choose_action(player: Dict[str, Any], allies: List[Dict[str, Any]], enemies: List[Dict[str, Any]], action_type_filter: Optional[str] = None) -> Optional[Dict[str, Any]]:
    """
    AI chọn kỹ năng tốt nhất để sử dụng dựa trên tình huống chiến đấu.

    Args:
        player: Đối tượng người chơi (AI) đang hành động.
        allies: Danh sách các đồng đội.
        enemies: Danh sách các kẻ địch.
        action_type_filter: Lọc kỹ năng theo 'quick' hoặc 'normal'.

    Returns:
        Một dictionary chứa tên hành động, ví dụ {'name': 'Tên Kỹ Năng'} hoặc {'name': 'use_heal_potion'}.
    """
    current_class = player['class']
    base_class = get_base_class(current_class)

    # Khởi tạo ai_plan nếu chưa có. Reset kế hoạch vào đầu mỗi lượt đầy đủ (khi filter là None hoặc quick)
    if 'ai_plan' not in player or action_type_filter == 'quick':
        player['ai_plan'] = {'actions': []}

    # Nếu có kế hoạch đã được tạo, thực hiện hành động tiếp theo phù hợp
    if player['ai_plan']['actions']:
        # SỬA LỖI TYPEERROR: Thêm kiểm tra `if action`
        for i, action in enumerate(player['ai_plan']['actions']):
            if action:
                skill_data = SKILLS_DICT.get(action['name'], {})
                current_action_type = skill_data.get('action_type', 'normal')
                if current_action_type == action_type_filter:
                    # Không cần return ở đây nữa vì logic đã được chuyển vào hàm _assassin_ai
                    pass

    # Ưu tiên logic của lớp hiện tại (lớp tiến hóa), nếu không có thì mới dùng logic của lớp gốc.
    ai_logic = CLASS_AI_LOGIC.get(current_class)
    if not ai_logic:
        ai_logic = CLASS_AI_LOGIC.get(base_class)

    # --- BỘ ĐIỀU PHỐI AI ---
    # Gọi hàm AI tương ứng với lớp nhân vật
    if 'Sát thủ' in base_class:
        return get_assassin_plan(player, enemies, action_type_filter)
    elif 'Chiến binh' in base_class:
        return get_warrior_plan(player, enemies, action_type_filter)
    # Thêm các điều kiện else if cho các lớp khác ở đây
    elif 'Pháp sư' in base_class:
        return get_mage_plan(player, enemies, action_type_filter)
    elif 'Cung Thủ' in base_class:
        return get_archer_plan(player, enemies, action_type_filter)
    elif 'Nhà Nguyền Rủa' in base_class:
        return get_warlock_plan(player, enemies, action_type_filter)
    elif 'Mục sư' in base_class:
        return get_cleric_plan(player, enemies, action_type_filter)
    elif 'Triệu hồi sư' in base_class:
        return get_summoner_plan(player, enemies, action_type_filter)
    elif 'Chiến Binh Cổ Ngữ' in base_class:
        return get_rune_warrior_plan(player, enemies, action_type_filter)

    # --- ƯU TIÊN THỬ NGHIỆM KỸ NĂNG MỚI ---
    for skill in player.get('skills', []):
        if skill.get('usage_priority_counter', 0) > 0:
            skill_name = skill['name']
            skill_data = SKILLS_DICT.get(skill_name, {})
            # Kiểm tra xem có phải loại hành động phù hợp và có thể dùng không
            if (not action_type_filter or skill_data.get('action_type', 'normal') == action_type_filter) and \
               skill_name not in player.get('skill_cooldowns', {}) and \
               player.get('mana', 0) >= skill_data.get('cost', 0):
                
                slow_print(f"   -> {BRIGHT_CYAN}[AI] Muốn thử nghiệm kỹ năng mới: {skill_name}!{RESET}")
                skill['usage_priority_counter'] -= 1 # Giảm bộ đếm sau khi quyết định sử dụng
                return skill

    # --- LOGIC AI CHUNG (FALLBACK) ---
    if not ai_logic:
        return {'name': 'attack'} if action_type_filter == 'normal' else None

    # --- Logic ưu tiên dùng vật phẩm (ghi đè mọi quyết định khác) ---
    # Chỉ dùng vật phẩm trong lượt hành động thường
    if action_type_filter == 'normal' or action_type_filter is None:
        # 1. Ưu tiên dùng bình máu khi nguy kịch
        if player.get('hp', 0) / player.get('max_hp', 1) < 0.25 and player.get('consumables', {}).get('use_heal_potion', 0) > 0:
            slow_print(f"   -> {BRIGHT_YELLOW}[AI TÍNH TOÁN] Máu quá thấp, ưu tiên dùng Bình Máu!{RESET}")
            return {'name': 'use_heal_potion'}

        # 2. Ưu tiên dùng bình mana nếu cạn kiệt và có kỹ năng mạnh để dùng
        # (Chỉ khi không trong tình trạng nguy hiểm về máu)
        if player.get('mana', 0) < 20 and player.get('max_mana', 0) > 0 and player.get('consumables', {}).get('use_mana_potion', 0) > 0:
            # Kiểm tra xem có kỹ năng nào tốn nhiều mana mà AI muốn dùng không
            if any(SKILLS_DICT.get(s['name'], {}).get('cost', 0) > 20 for s in player.get('skills', [])):
                slow_print(f"   -> {BRIGHT_YELLOW}[AI TÍNH TOÁN] Cạn kiệt mana, cần hồi phục để dùng kỹ năng mạnh!{RESET}")
                return {'name': 'use_mana_potion'}

    # Lọc ra các kỹ năng có thể sử dụng (không hồi chiêu, đủ năng lượng)
    available_skills = []
    for skill in player.get('skills', []):
        skill_name = skill.get('name')
        if not skill_name: continue

        skill_data = SKILLS_DICT.get(skill_name, {})
        skill_action_type = skill_data.get('action_type', 'normal') # Mặc định là normal

        # Lọc theo loại hành động
        if action_type_filter and skill_action_type != action_type_filter:
            continue

        if skill_name not in player.get('skill_cooldowns', {}) and player.get('mana', 0) >= skill_data.get('cost', 0):
            available_skills.append(skill)

    if not available_skills:
        return None # Không có kỹ năng nào để dùng

    # 1. Xác định tình huống hiện tại
    current_situation = 'default'
    for situation_name, condition_func in ai_logic.get('situations', {}).items():
        if condition_func(player, allies, enemies):
            current_situation = situation_name
            break # Dừng ở tình huống ưu tiên cao nhất được thỏa mãn

    # 2. Lấy danh sách ưu tiên kỹ năng cho tình huống này
    priority_list = ai_logic['skill_priorities'].get(current_situation, [])
    if not priority_list:
        priority_list = ai_logic['skill_priorities'].get('default', [])

    # 3. Chấm điểm cho từng kỹ năng
    best_skill = None
    highest_score = -1

    for skill in available_skills:
        score = 0
        skill_type = skill.get('type')
        skill_data = SKILLS_DICT.get(skill.get('name'), {})

        # a. Điểm thưởng đặc biệt cho kỹ năng Huyết Thống
        if skill_data.get('is_bloodline_skill') and 'BloodlineSkill' in priority_list:
            # Thưởng một lượng điểm rất lớn để ưu tiên tuyệt đối
            score += 1000

        # a. Điểm cơ bản dựa trên vị trí trong danh sách ưu tiên
        try:
            # Kỹ năng càng ở đầu danh sách ưu tiên, điểm càng cao
            score = (len(priority_list) - priority_list.index(skill_type)) * 100
        except ValueError:
            score = 10 # Điểm mặc định cho kỹ năng không có trong danh sách

        # b. Thưởng điểm theo ngữ cảnh (có thể mở rộng thêm)
        if skill_type == 'MultiTargetDamage' and len(enemies) > 1:
            score += 20 * len(enemies) # Càng nhiều địch, dùng skill AOE càng có lợi

        # c. Thưởng điểm cho kỹ năng combo (LOGIC CẢI TIẾN)
        # Nếu đây là kỹ năng "mồi" (Setup) và AI cũng đã học kỹ năng "kết thúc" (Finisher),
        # thưởng điểm rất cao để AI ưu tiên bắt đầu chuỗi combo.
        if skill_type == 'ComboSetup':
            # Kiểm tra xem người chơi có kỹ năng Finisher tương ứng trong danh sách kỹ năng đã học không
            has_finisher = any(s.get('type') == 'ComboFinisher' for s in player.get('skills', []))
            if has_finisher:
                score += 150 # Thưởng điểm rất cao để khuyến khích bắt đầu combo

        # e. Thưởng điểm cho kỹ năng "xả" (Spender) khi có nhiều tài nguyên
        if skill_data.get('skill_type') == 'ComboFinisher': # Sửa lại để đọc từ skill_data
            combo_points = player.get('combo_points', 0)
            if combo_points >= 3:
                slow_print(f"   -> {BRIGHT_YELLOW}[AI TÍNH TOÁN] Có {combo_points} điểm combo, ưu tiên kỹ năng kết liễu!{RESET}")
                score += 50 * combo_points # Càng nhiều điểm combo, càng muốn xả
        
        # Logic chung cho các kỹ năng "xả" tài nguyên (Focus, Faith, Rage, etc.)
        consumes_data = SKILLS_DICT.get(skill.get('name'), {}).get('consumes', {})
        if consumes_data: # Sửa lại để đọc từ skill_data
            resource_name = consumes_data.get('resource')
            if resource_name and resource_name != 'mana': # Bỏ qua mana
                current_resource = player.get(resource_name, 0)
                cost = consumes_data.get('cost') # Chi phí cố định
                if cost: # Dành cho các kỹ năng có cost cố định (Rage, Faith)
                    if current_resource >= cost:
                        slow_print(f"   -> {BRIGHT_YELLOW}[AI TÍNH TOÁN] Đủ {resource_name.replace('_', ' ').title()}, ưu tiên kỹ năng mạnh!{RESET}")
                        score += current_resource * 2
                else: # Dành cho các kỹ năng tiêu thụ toàn bộ (Focus, Runes)
                    if current_resource >= 3: # Chỉ xả khi có từ 3 điểm trở lên
                        slow_print(f"   -> {BRIGHT_YELLOW}[AI TÍNH TOÁN] Có {current_resource} {resource_name.replace('_', ' ').title()}, ưu tiên xả sát thương!{RESET}")
                        score += current_resource * 40

        # d. Chọn kỹ năng có điểm cao nhất
        if score > highest_score:
            highest_score = score
            best_skill = skill

    return best_skill

def ai_decide_learn_bloodline_skill(player: Dict[str, Any], skill: Dict[str, Any]) -> bool:
    """AI quyết định có học kỹ năng Huyết Thống hay không."""
    # AI luôn học kỹ năng Huyết Thống mới vì chúng rất mạnh
    slow_print(f"{BRIGHT_CYAN}[AI DECISION] {player['name']} nhận ra sức mạnh của Huyết Thống và quyết định hấp thụ nó!{RESET}")
    return True

def ai_decide_merchant_deal(player: Dict[str, Any], item: Dict[str, Any]) -> bool:
    """AI quyết định có mua vật phẩm từ thương nhân hay không."""
    # AI sẽ mua nếu vật phẩm là một nâng cấp đáng kể và có đủ tiền
    item_score = calculate_item_score(player, item)
    current_item = player.get('equipment', {}).get(item.get('slot'))
    current_score = calculate_item_score(player, current_item)
    price = item.get('price', 9999)

    if item_score > current_score * 1.2 and player.get('gold', 0) >= price:
        slow_print(f"{BRIGHT_CYAN}[AI DECISION] {player['name']} thấy đây là một món hời và quyết định mua!{RESET}")
        player['gold'] -= price
        return True
    slow_print(f"{BRIGHT_CYAN}[AI DECISION] {player['name']} xem xét và quyết định không mua.{RESET}")
    return False

def ai_decide_essence_deal(player: Dict[str, Any], item: Dict[str, Any]) -> bool:
    """AI quyết định có đổi Tinh chất lấy vật phẩm hiếm không."""
    # AI sẽ đổi nếu vật phẩm là một nâng cấp lớn và có đủ Tinh chất
    item_score = calculate_item_score(player, item)
    current_item = player.get('equipment', {}).get(item.get('slot'))
    current_score = calculate_item_score(player, current_item)
    price = item.get('essence_price', 999)

    if item_score > current_score * 1.5 and player.get('essence', 0) >= price:
        slow_print(f"{BRIGHT_CYAN}[AI DECISION] {player['name']} nhận thấy sức mạnh tiềm ẩn và quyết định trao đổi Tinh chất!{RESET}")
        player['essence'] -= price
        return True
    slow_print(f"{BRIGHT_CYAN}[AI DECISION] {player['name']} cảm thấy cái giá quá đắt và từ chối.{RESET}")
    return False

def ai_decide_altar_pray(player: Dict[str, Any]) -> bool:
    """AI quyết định có cầu nguyện ở bàn thờ bí ẩn không."""
    # AI sẽ cầu nguyện nếu máu không quá thấp (để tránh rủi ro bị debuff)
    if player.get('hp', 0) / player.get('max_hp', 1) > 0.6:
        slow_print(f"{BRIGHT_CYAN}[AI DECISION] {player['name']} cảm nhận được một luồng năng lượng và quyết định thử vận may.{RESET}")
        return True
    slow_print(f"{BRIGHT_CYAN}[AI DECISION] {player['name']} cảm thấy không an toàn và quyết định bỏ qua.{RESET}")
    return False

def ai_decide_skill_challenge(player: Dict[str, Any]) -> Optional[str]:
    """AI quyết định có tham gia thử thách kỹ năng không."""
    # AI sẽ luôn tham gia nếu có kỹ năng có thể nâng cấp
    slow_print(f"{BRIGHT_CYAN}[AI DECISION] {player['name']} luôn tìm kiếm cơ hội để mạnh hơn và chấp nhận thử thách!{RESET}")
    # Logic chọn kỹ năng để thử thách có thể được thêm vào đây
    return "some_skill" # Placeholder

def ai_decide_gamble(player: Dict[str, Any], bet_amount: int) -> bool:
    """AI quyết định có tham gia trò chơi may rủi không."""
    # AI sẽ chơi nếu có nhiều hơn 5 lần số tiền cược
    if player.get('gold', 0) > bet_amount * 5:
        slow_print(f"{BRIGHT_CYAN}[AI DECISION] {player['name']} cảm thấy vận may đang mỉm cười và quyết định chơi!{RESET}")
        return True
    slow_print(f"{BRIGHT_CYAN}[AI DECISION] {player['name']} không muốn mạo hiểm và từ chối.{RESET}")
    return False

import random
from utils.display import slow_print, BRIGHT_CYAN, RESET
from player.classes import get_base_class, CLASS_STAT_WEIGHTS

def ai_choose_skill_upgrade(monster, skill_name, upgrade_options):
    """
    AI tự động chọn một hướng nâng cấp cho kỹ năng dựa trên các lựa chọn có sẵn.
    """
    slow_print(f"\n{BRIGHT_CYAN}[AI] {monster['name']} đang cân nhắc nâng cấp cho kỹ năng {skill_name}...{RESET}")

    if not upgrade_options:
        return None

    best_choice = None
    highest_score = -1
    base_class = get_base_class(monster.get('class', ''))
    weights = CLASS_STAT_WEIGHTS.get(base_class, {})

    for option in upgrade_options:
        score = 0
        upgrade_type = option.get('type', '')

        if 'increase_power' in upgrade_type or 'increase_combo_dmg' in upgrade_type:
            score += 100 * weights.get('attack', 0.5)
        elif 'increase_crit' in upgrade_type:
            score += 80 * weights.get('crit', 0.5)
        elif 'add_effect' in upgrade_type:
            score += 70
        elif 'increase' in upgrade_type and 'chance' in upgrade_type:
            score += 60
        else:
            score += 20

        score += random.uniform(0, 10)

        if score > highest_score:
            highest_score = score
            best_choice = option

    if not best_choice:
        # Ensure we are choosing from a list of dictionaries
        if isinstance(upgrade_options, list):
            best_choice = random.choice(upgrade_options)
        else: # Fallback for old dictionary structure
            best_choice = {"name": "N/A"} # Placeholder to avoid crash

    slow_print(f"{BRIGHT_CYAN}[AI Quyết định] {monster['name']} đã chọn nâng cấp: {best_choice.get('desc', 'một nâng cấp bí ẩn')}!{RESET}")
    return best_choice

def ai_decide_training(player: Dict[str, Any], training_cost: int) -> Optional[str]:
    """AI quyết định có trả tiền để huấn luyện kỹ năng không."""
    # AI sẽ huấn luyện kỹ năng có level thấp nhất nếu đủ tiền
    if player.get('gold', 0) >= training_cost:
        skills = player.get('skills', [])
        if not skills:
            return None
        # Tìm kỹ năng có level thấp nhất
        skill_to_train = min(skills, key=lambda s: s.get('level', 1))
        slow_print(f"{BRIGHT_CYAN}[AI DECISION] {player['name']} quyết định đầu tư vào bản thân và trả tiền để huấn luyện kỹ năng '{skill_to_train['name']}'.{RESET}")
        return skill_to_train['name']
    slow_print(f"{BRIGHT_CYAN}[AI DECISION] {player['name']} không đủ tiền để huấn luyện.{RESET}")
    return None

def ai_choose_skill_evolution(player: Dict[str, Any], evolution_options: Dict[str, Any]) -> str:
    """
    AI tự động chọn một nhánh tiến hóa cho kỹ năng dựa trên các chỉ số hiện tại,
    điểm mạnh, điểm yếu và vai trò của lớp nhân vật.
    """
    slow_print(f"\n{BRIGHT_CYAN}[AI TÍNH TOÁN] {player['name']} đang phân tích các hướng tiến hóa...{RESET}")

    best_choice = None
    highest_score = -1
    base_class = get_base_class(player['class'])
    weights = CLASS_STAT_WEIGHTS.get(base_class, {})

    for evo_name, evo_data in evolution_options.items():
        score = 0.0
        mods = evo_data.get('mods', {})

        # 1. Đánh giá dựa trên chỉ số cộng thêm và trọng số của class
        if 'damage_multiplier_bonus' in mods:
            score += mods['damage_multiplier_bonus'] * 100 * weights.get('attack', 0.5)

        # 2. Đánh giá dựa trên hiệu ứng mới được thêm vào
        if 'add_effect' in mods:
            effect_name = mods['add_effect'].get('name')
            if effect_name == 'stun':
                score += 80
            elif effect_name in ['armor_break', 'weakened']:
                score += 60
            else:
                score += 30

        # 3. Thêm một chút ngẫu nhiên
        score += random.uniform(0, 15)

        if score > highest_score:
            highest_score = score
            best_choice = evo_name

    return best_choice if best_choice else random.choice(list(evolution_options.keys()))

def ai_decide_loot(player: Dict[str, Any], loot_item: Dict[str, Any]) -> str:
    """
    AI quyết định phải làm gì với một vật phẩm nhặt được.
    Nó có thể quyết định: 'equip' (trang bị), 'learn' (học), 'store' (cất vào kho), hoặc 'ignore' (bỏ qua).

    Args:
        player: The player object.
        loot_item: The new item that was dropped.

    Returns:
        Một chuỗi đại diện cho hành động của AI.
    """
    item_type = loot_item.get('type')

    # --- Logic cho Vật phẩm tiêu thụ có lợi tức thì ---
    if item_type == 'consumable':
        if loot_item.get('effect') == 'exp_boost':
            slow_print(f"{BRIGHT_CYAN}[AI ANALYSIS] Phát hiện Tinh Chất Kinh Nghiệm. Quyết định sử dụng ngay!{RESET}")
            return 'use_immediately'

    # --- Logic cho Sách Kỹ năng ---
    if item_type == 'skillbook':
        skill_name = loot_item.get('skill_name', '')
        skill_data = SKILLS_DICT.get(skill_name, {})

        # Kiểm tra xem đã biết kỹ năng này chưa
        if skill_name in {s['name'] for s in player.get('skills', [])}:
            slow_print(f"{BRIGHT_CYAN}[AI ANALYSIS] Đã biết kỹ năng '{skill_name}'. Quyết định phân giải để lấy tài nguyên.{RESET}")
            return 'dismantle'

        # Đánh giá xem kỹ năng có phù hợp không
        base_class = get_base_class(player['class'])
        weights = CLASS_STAT_WEIGHTS.get(base_class, {})
        skill_type = skill_data.get('type')
        
        # Logic đánh giá đơn giản: Nếu là skill damage và class có weight attack cao thì học.
        # Nếu là skill heal/buff và class có weight healing_power/defense cao thì học.
        is_good_fit = False
        if skill_type in ['damage', 'attack'] and weights.get('attack', 0) > 0.8:
            is_good_fit = True
        elif skill_type == 'heal' and weights.get('healing_power', 0) > 1.0:
            is_good_fit = True
        elif skill_type == 'buff' and 'def' in skill_data.get('effect', ''): # Nếu là buff phòng thủ
             if weights.get('defense', 0) > 0.8:
                is_good_fit = True

        if is_good_fit:
            slow_print(f"{BRIGHT_CYAN}[AI ANALYSIS] Kỹ năng '{skill_name}' có vẻ phù hợp. Quyết định học!{RESET}")
            return 'learn'
        else:
            slow_print(f"{BRIGHT_CYAN}[AI ANALYSIS] Kỹ năng '{skill_name}' không phù hợp với lối chơi hiện tại. Quyết định phân giải.{RESET}")
            return 'dismantle'

    # --- Logic cho Trang bị ---
    elif loot_item.get('slot'):
        item_slot = loot_item.get('slot')
        current_item = player.get('equipment', {}).get(item_slot)

        new_item_score = calculate_item_score(player, loot_item)
        current_item_score = calculate_item_score(player, current_item)

        slow_print(f"{BRIGHT_CYAN}[AI ANALYSIS] Đang đánh giá {loot_item['name']} (Điểm: {new_item_score:.2f}) so với vật phẩm hiện tại (Điểm: {current_item_score:.2f})...{RESET}")

        if new_item_score > current_item_score:
            slow_print(f"{BRIGHT_YELLOW}[AI DECISION] {player['name']} quyết định trang bị {loot_item['name']}!{RESET}")
            return 'equip'
        else:
            # Nếu không phải là nâng cấp, nhưng vẫn là đồ tốt (ví dụ: điểm > 50% đồ hiện tại), thì cất đi
            if new_item_score > current_item_score * 0.5:
                slow_print(f"{BRIGHT_CYAN}[AI DECISION] Vật phẩm này không phải là nâng cấp, nhưng có tiềm năng. Cất vào kho.{RESET}")
                return 'store' # Cất vào kho
            else:
                slow_print(f"{BRIGHT_CYAN}[AI DECISION] Vật phẩm này quá yếu. Quyết định phân giải.{RESET}")
                return 'dismantle' # Phân giải vật phẩm yếu
    else:
        return 'ignore' # Bỏ qua các loại vật phẩm không xác định (như sách đã học)

def ai_decide_learn_bloodline_skill(player: Dict[str, Any], skill: Dict[str, Any]) -> bool:
    """AI quyết định có học kỹ năng Huyết Thống hay không."""
    # AI luôn học kỹ năng Huyết Thống mới vì chúng rất mạnh
    slow_print(f"{BRIGHT_CYAN}[AI DECISION] {player['name']} nhận ra sức mạnh của Huyết Thống và quyết định hấp thụ nó!{RESET}")
    return True

def ai_decide_merchant_deal(player: Dict[str, Any], item: Dict[str, Any]) -> bool:
    """AI quyết định có mua vật phẩm từ thương nhân hay không."""
    # AI sẽ mua nếu vật phẩm là một nâng cấp đáng kể và có đủ tiền
    item_score = calculate_item_score(player, item)
    current_item = player.get('equipment', {}).get(item.get('slot'))
    current_score = calculate_item_score(player, current_item)
    price = item.get('price', 9999)

    if item_score > current_score * 1.2 and player.get('gold', 0) >= price:
        slow_print(f"{BRIGHT_CYAN}[AI DECISION] {player['name']} thấy đây là một món hời và quyết định mua!{RESET}")
        player['gold'] -= price
        return True
    slow_print(f"{BRIGHT_CYAN}[AI DECISION] {player['name']} xem xét và quyết định không mua.{RESET}")
    return False

def ai_decide_essence_deal(player: Dict[str, Any], item: Dict[str, Any]) -> bool:
    """AI quyết định có đổi Tinh chất lấy vật phẩm hiếm không."""
    # AI sẽ đổi nếu vật phẩm là một nâng cấp lớn và có đủ Tinh chất
    item_score = calculate_item_score(player, item)
    current_item = player.get('equipment', {}).get(item.get('slot'))
    current_score = calculate_item_score(player, current_item)
    price = item.get('essence_price', 999)

    if item_score > current_score * 1.5 and player.get('essence', 0) >= price:
        slow_print(f"{BRIGHT_CYAN}[AI DECISION] {player['name']} nhận thấy sức mạnh tiềm ẩn và quyết định trao đổi Tinh chất!{RESET}")
        player['essence'] -= price
        return True
    slow_print(f"{BRIGHT_CYAN}[AI DECISION] {player['name']} cảm thấy cái giá quá đắt và từ chối.{RESET}")
    return False

def ai_decide_altar_pray(player: Dict[str, Any]) -> bool:
    """AI quyết định có cầu nguyện ở bàn thờ bí ẩn không."""
    # AI sẽ cầu nguyện nếu máu không quá thấp (để tránh rủi ro bị debuff)
    if player.get('hp', 0) / player.get('max_hp', 1) > 0.6:
        slow_print(f"{BRIGHT_CYAN}[AI DECISION] {player['name']} cảm nhận được một luồng năng lượng và quyết định thử vận may.{RESET}")
        return True
    slow_print(f"{BRIGHT_CYAN}[AI DECISION] {player['name']} cảm thấy không an toàn và quyết định bỏ qua.{RESET}")
    return False

def ai_decide_skill_challenge(player: Dict[str, Any]) -> Optional[str]:
    """AI quyết định có tham gia thử thách kỹ năng không."""
    # AI sẽ luôn tham gia nếu có kỹ năng có thể nâng cấp
    slow_print(f"{BRIGHT_CYAN}[AI DECISION] {player['name']} luôn tìm kiếm cơ hội để mạnh hơn và chấp nhận thử thách!{RESET}")
    # Logic chọn kỹ năng để thử thách có thể được thêm vào đây
    return "some_skill" # Placeholder

def ai_decide_gamble(player: Dict[str, Any], bet_amount: int) -> bool:
    """AI quyết định có tham gia trò chơi may rủi không."""
    # AI sẽ chơi nếu có nhiều hơn 5 lần số tiền cược
    if player.get('gold', 0) > bet_amount * 5:
        slow_print(f"{BRIGHT_CYAN}[AI DECISION] {player['name']} cảm thấy vận may đang mỉm cười và quyết định chơi!{RESET}")
        return True
    slow_print(f"{BRIGHT_CYAN}[AI DECISION] {player['name']} không muốn mạo hiểm và từ chối.{RESET}")
    return False

import random
from utils.display import slow_print, BRIGHT_CYAN, RESET
from player.classes import get_base_class, CLASS_STAT_WEIGHTS

def ai_choose_skill_upgrade(monster, skill_name, upgrade_options):
    """
    AI tự động chọn một hướng nâng cấp cho kỹ năng dựa trên các lựa chọn có sẵn.
    """
    slow_print(f"\n{BRIGHT_CYAN}[AI] {monster['name']} đang cân nhắc nâng cấp cho kỹ năng {skill_name}...{RESET}")

    if not upgrade_options:
        return None

    best_choice = None
    highest_score = -1
    base_class = get_base_class(monster.get('class', ''))
    weights = CLASS_STAT_WEIGHTS.get(base_class, {})

    for option in upgrade_options:
        score = 0
        upgrade_type = option.get('type', '')

        if 'increase_power' in upgrade_type or 'increase_combo_dmg' in upgrade_type:
            score += 100 * weights.get('attack', 0.5)
        elif 'increase_crit' in upgrade_type:
            score += 80 * weights.get('crit', 0.5)
        elif 'add_effect' in upgrade_type:
            score += 70
        elif 'increase' in upgrade_type and 'chance' in upgrade_type:
            score += 60
        else:
            score += 20

        score += random.uniform(0, 10)

        if score > highest_score:
            highest_score = score
            best_choice = option

    if not best_choice:
        # Ensure we are choosing from a list of dictionaries
        if isinstance(upgrade_options, list):
            best_choice = random.choice(upgrade_options)
        else: # Fallback for old dictionary structure
            best_choice = {"name": "N/A"} # Placeholder to avoid crash

    slow_print(f"{BRIGHT_CYAN}[AI Quyết định] {monster['name']} đã chọn nâng cấp: {best_choice.get('desc', 'một nâng cấp bí ẩn')}!{RESET}")
    return best_choice

def ai_decide_training(player: Dict[str, Any], training_cost: int) -> Optional[str]:
    """AI quyết định có trả tiền để huấn luyện kỹ năng không."""
    # AI sẽ huấn luyện kỹ năng có level thấp nhất nếu đủ tiền
    if player.get('gold', 0) >= training_cost:
        skills = player.get('skills', [])
        if not skills:
            return None
        # Tìm kỹ năng có level thấp nhất
        skill_to_train = min(skills, key=lambda s: s.get('level', 1))
        slow_print(f"{BRIGHT_CYAN}[AI DECISION] {player['name']} quyết định đầu tư vào bản thân và trả tiền để huấn luyện kỹ năng '{skill_to_train['name']}'.{RESET}")
        return skill_to_train['name']
    slow_print(f"{BRIGHT_CYAN}[AI DECISION] {player['name']} không đủ tiền để huấn luyện.{RESET}")
    return None

def ai_choose_skill_evolution(player: Dict[str, Any], evolution_options: Dict[str, Any]) -> str:
    """
    AI tự động chọn một nhánh tiến hóa cho kỹ năng dựa trên các chỉ số hiện tại,
    điểm mạnh, điểm yếu và vai trò của lớp nhân vật.
    """
    slow_print(f"\n{BRIGHT_CYAN}[AI TÍNH TOÁN] {player['name']} đang phân tích các hướng tiến hóa...{RESET}")

    best_choice = None
    highest_score = -1
    base_class = get_base_class(player['class'])
    weights = CLASS_STAT_WEIGHTS.get(base_class, {})

    for evo_name, evo_data in evolution_options.items():
        score = 0.0
        mods = evo_data.get('mods', {})

        # 1. Đánh giá dựa trên chỉ số cộng thêm và trọng số của class
        if 'damage_multiplier_bonus' in mods:
            score += mods['damage_multiplier_bonus'] * 100 * weights.get('attack', 0.5)

        # 2. Đánh giá dựa trên hiệu ứng mới được thêm vào
        if 'add_effect' in mods:
            effect_name = mods['add_effect'].get('name')
            if effect_name == 'stun':
                score += 80
            elif effect_name in ['armor_break', 'weakened']:
                score += 60
            else:
                score += 30

        # 3. Thêm một chút ngẫu nhiên
        score += random.uniform(0, 15)

        if score > highest_score:
            highest_score = score
            best_choice = evo_name

    return best_choice if best_choice else random.choice(list(evolution_options.keys()))