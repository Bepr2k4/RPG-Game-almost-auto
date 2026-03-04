# d:\testSomething\combat\action_manager.py

import random
from utils.display import slow_print, BRIGHT_RED, RESET, BRIGHT_YELLOW, BRIGHT_CYAN
from utils.helper import roll_chance, clamp
from combat.status_effects import apply_status_effect, get_status_value
from player.classes import gain_skill_xp
from data.skills import SKILLS_DICT
from combat.action_registry import ACTION_HANDLERS
from combat.combat_utils import _generic_skill_handler, _handle_resource_consumption

def get_skill_level(actor, skill_name):
    """Lấy cấp độ của một kỹ năng từ actor."""
    for skill in actor.get('skills', []):
        if skill.get('name') == skill_name:
            return skill.get('level', 1)
    return 1 # Trả về 1 nếu không tìm thấy kỹ năng

def get_skill_object(actor, skill_name):
    """Lấy đối tượng kỹ năng đầy đủ từ actor."""
    for skill in actor.get('skills', []):
        if skill.get('name') == skill_name:
            return skill
    return None

def calculate_damage(actor, target, action, actor_type):
    """
    Tính toán sát thương cuối cùng, bao gồm các yếu tố như crit, evasion, block.
    Hàm này giờ đây là trung tâm của việc tính toán sát thương.
    """
    # 1. Lấy chỉ số cơ bản
    actor_attack = actor.get('attack', 1)
    target_defense = target.get('defense', 0)
    
    # 2. Xử lý các chỉ số độc nhất của các lớp nhân vật (chỉ áp dụng cho player)
    # SỬA LỖI & CẢI TIẾN: Áp dụng đúng và đủ các chỉ số độc nhất cho đòn đánh thường
    if actor_type == 'player':
        # Lấy class gốc phòng trường hợp đã tiến hóa
        from player.classes import get_base_class
        base_class = get_base_class(actor.get('class'))

        if base_class == 'Chiến binh':
            # Đòn đánh của chiến binh được tăng sức mạnh bởi Rage Power
            actor_attack *= actor.get('rage_power', 1.0)
        elif base_class == 'Pháp sư':
            # Sát thương cơ bản được khuếch đại bởi Arcane Mastery
            actor_attack *= actor.get('arcane_mastery', 1.0)
        elif base_class == 'Sát thủ':
            # Sát thương được tăng bởi Shadow Affinity
            actor_attack *= actor.get('shadow_affinity', 1.0)
        elif base_class == 'Cung Thủ':
             # Sát thương được tăng bởi Precision
             actor_attack *= actor.get('precision', 1.0)
        elif base_class == 'Mục sư':
             # Sát thương được tăng bởi Divinity
             actor_attack *= actor.get('divinity', 1.0)
        elif base_class == 'Nhà Nguyền Rủa':
             # Sát thương được tăng bởi Curse Intensity
             actor_attack *= actor.get('curse_intensity', 1.0)
        elif base_class == 'Chiến Binh Cổ Ngữ':
             # Sát thương được tăng bởi Rune Attunement
             actor_attack *= actor.get('rune_attunement', 1.0)
        elif base_class == 'Triệu hồi sư':
             # Đòn đánh tay của Triệu hồi sư cũng được hưởng lợi từ Pact Strength
             actor_attack *= (1 + (actor.get('pact_strength', 1.0) - 1.0) * 0.5) # Tăng 50% hiệu quả

    # 3. Xuyên giáp (Armor Penetration)
    armor_pen = actor.get('armor_penetration', 0)
    effective_defense = max(0, target_defense * (1 - armor_pen))

    # 4. Tính sát thương cơ bản (base damage)
    # Công thức mới: (Attack^2) / (Attack + Defense)
    # Điều này giúp giảm thiểu trường hợp sát thương bằng 0 và scale tốt hơn.
    base_dmg_raw = (actor_attack ** 2) / (actor_attack + effective_defense)
    
    # Thêm một chút ngẫu nhiên để sát thương không quá dễ đoán
    base_dmg = int(base_dmg_raw * random.uniform(0.9, 1.1))

    # 5. Xử lý các hiệu ứng đặc biệt (Crit, Evasion, Block)
    is_crit = False
    is_evaded = False
    is_blocked = False
    final_dmg = base_dmg

    # Evasion check
    if roll_chance(target.get('evasion', 0)):
        is_evaded = True
        final_dmg = 0
    else:
        # Block check (chỉ xảy ra nếu không né)
        if roll_chance(target.get('block_chance', 0)):
            is_blocked = True
            block_reduction = get_status_value(target, 'block_power', default=0.5) # Lấy sức mạnh block từ status, mặc định 50%
            final_dmg = int(final_dmg * (1 - block_reduction))
        
        # Crit check (chỉ xảy ra nếu không né)
        # Sửa lỗi: Sát thương chí mạng không nên nhân đôi sau khi đã bị block giảm
        crit_chance = actor.get('crit', 0)
        if roll_chance(crit_chance):
            is_crit = True
            crit_multiplier = actor.get('crit_damage', 1.5)
            # Nếu đã bị block, chỉ nhân phần sát thương sau khi block
            # Nếu không, nhân sát thương gốc
            if is_blocked:
                 final_dmg = int(base_dmg * (1 - block_reduction) * crit_multiplier)
            else:
                 final_dmg = int(base_dmg * crit_multiplier)


    return {
        'base_dmg': base_dmg,
        'final_dmg': max(1, final_dmg) if not is_evaded else 0, # SỬA LỖI: Đảm bảo sát thương tối thiểu là 1 nếu không né được
        'is_crit': is_crit,
        'is_evaded': is_evaded,
        'is_blocked': is_blocked
    }

def execute_action(actor, target, action, actor_type):
    """
    Thực thi một hành động (tấn công hoặc kỹ năng) và trả về kết quả.
    Hàm này là trung tâm điều phối hành động.
    """
    prefix = f"[{actor_type.upper()}]"
    color = BRIGHT_RED if actor_type == 'player' else BRIGHT_CYAN
    
    # --- Tính toán sát thương cơ bản MỘT LẦN DUY NHẤT ---
    dmg_result = calculate_damage(actor, target, action, actor_type)
    base_dmg = dmg_result['base_dmg']
    final_dmg = dmg_result['final_dmg']

    # --- Hiển thị thông báo né/block/crit ---
    if dmg_result['is_evaded']:
        slow_print(f"{prefix} {color}{actor['name']} tấn công nhưng {target['name']} đã né được!{RESET}")
        # Thưởng kinh nghiệm cho kỹ năng né nếu có
        gain_skill_xp(target, 'Né Tránh', 1)
        return
    
    if dmg_result['is_blocked']:
        slow_print(f"{prefix} {BRIGHT_YELLOW}{target['name']} đã chặn đòn tấn công của {actor['name']}!{RESET}")
        # Thưởng kinh nghiệm cho kỹ năng block nếu có
        gain_skill_xp(target, 'Đỡ Đòn', 1)

    if dmg_result['is_crit']:
        slow_print(f"{prefix} {BRIGHT_YELLOW}Đòn chí mạng!{RESET}")
        # Thưởng kinh nghiệm cho kỹ năng crit nếu có
        gain_skill_xp(actor, 'Chí Mạng', 1)

    # --- Xử lý hành động ---
    # Nếu là tấn công thường
    if action == 'attack':
        # Áp dụng sát thương cuối cùng
        target['hp'] = clamp(target['hp'] - final_dmg, 0, target['max_hp'])
        slow_print(f"{prefix} {color}{actor['name']} gây {final_dmg} sát thương cho {target['name']}! ({target['hp']}/{target['max_hp']} HP){RESET}")
        # Thưởng kinh nghiệm cho kỹ năng tấn công cơ bản
        gain_skill_xp(actor, 'Tấn Công Cơ Bản', 1)
        return

    # Nếu là một kỹ năng
    skill_data = SKILLS_DICT.get(action)
    if not skill_data:
        slow_print(f"Lỗi: Không tìm thấy dữ liệu cho kỹ năng '{action}'")
        return

    # --- Xử lý tiêu thụ tài nguyên ---
    skill_level = get_skill_level(actor, action)
    details = {'action': action, 'prefix': prefix, 'color': color, 'skill_level': skill_level, 'actor_type': actor_type}
    if _handle_resource_consumption(actor, skill_data, details):
        return # Dừng lại nếu không đủ tài nguyên

    # --- Tìm và gọi handler tương ứng ---
    handler = ACTION_HANDLERS.get(action)
    if handler:
        handler(actor, target, base_dmg, details)
    else:
        # Nếu không có handler cụ thể, dùng handler chung
        _generic_skill_handler(actor, target, base_dmg, details)

    # --- Xử lý Cooldown ---
    cooldown = skill_data.get('cooldown')
    if cooldown:
        # Áp dụng giảm hồi chiêu từ trang bị/chỉ số
        cooldown_reduction = actor.get('cooldown_reduction', 0)
        actual_cooldown = max(0, cooldown * (1 - cooldown_reduction))
        if actual_cooldown > 0:
            actor.get('skill_cooldowns', {})[action] = actual_cooldown

    # --- Thưởng kinh nghiệm cho kỹ năng đã sử dụng ---
    gain_skill_xp(actor, action, 1)
    
    # --- Xử lý hiệu ứng tự áp dụng (self-inflicted) ---
    applies_effect = skill_data.get('applies_effect')
    if applies_effect:
        effect_name = applies_effect.get('name')
        duration = applies_effect.get('duration', 1)
        if effect_name:
            apply_status_effect(actor, effect_name, duration, owner=actor, actor_type=actor_type)
            slow_print(f"   -> {BRIGHT_YELLOW}{actor['name']} bị ảnh hưởng bởi {effect_name.replace('_', ' ').title()}!{RESET}")
