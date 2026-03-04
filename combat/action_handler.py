import random
from utils.helper import clamp, roll_chance
from data.skills import SKILLS_DICT, SKILL_COMBOS
from data.status_effects_data import STATUS_EFFECTS_DATA
from utils.display import slow_print, BRIGHT_RED, BRIGHT_GREEN, BRIGHT_YELLOW, BRIGHT_CYAN, RESET, BRIGHT_MAGENTA, ITALIC, BRIGHT_BLUE

from collections import defaultdict
from combat.action_registry import get_handler
from combat.action_handlers import core, summon, generic_combos
from combat.action_handlers.player_class import (warrior, mage, assassin, archer, cleric, summoner, warlock, rune_warrior)
from combat.combat_utils import _generic_skill_handler, gain_resource
from combat.status_effects import apply_status_effect


def _handle_detonate_debuff(actor, target, base_dmg, details):
    # note: Xử lý kỹ năng kích nổ các hiệu ứng trạng thái (debuff) trên mục tiêu, gây sát thương dựa trên số cộng dồn.
    skill_data = SKILLS_DICT.get(details['action'], {})
    detonate_data = skill_data.get('detonates_effect')
    if not detonate_data: return

    effect_to_detonate = detonate_data['name']
    
    if target.get('status') and effect_to_detonate in target['status']:
        effect_instance = target['status'][effect_to_detonate]
        stacks = effect_instance.get('stacks', 1)
        
        damage_per_stack = detonate_data.get('damage_per_stack', 0.5)
        total_damage = int(base_dmg * skill_data.get('power', 1.0) * (1 + stacks * damage_per_stack))
        
        slow_print(f"{details['prefix']} {actor['name']} kích nổ {stacks} cộng dồn {STATUS_EFFECTS_DATA[effect_to_detonate]['name']} trên người {target['name']}!")
        target['hp'] = clamp(target['hp'] - total_damage, 0, target['max_hp'])
        slow_print(f"   -> {BRIGHT_RED}Gây {total_damage} sát thương Hắc Ám!{RESET}")
        # logic: Xóa hiệu ứng khỏi mục tiêu sau khi nó bị kích nổ.
        del target['status'][effect_to_detonate]
    else:
        slow_print(f"{details['prefix']} {actor['name']} sử dụng {details['action']}, nhưng {target['name']} không có hiệu ứng để kích nổ!")


def _handle_environmental_interaction(actor, target, skill_element, region):
    # note: Xử lý tương tác giữa các nguyên tố kỹ năng và môi trường, tạo ra hiệu ứng chiến thuật.
    env_mods = region.get('environment_mods', {})
    # logic: Ví dụ về tương tác: dùng kỹ năng hệ Lửa trong môi trường có yếu tố Nước cao sẽ tạo ra hiệu ứng Mù.
    if skill_element == 'fire' and env_mods.get('water', 1.0) > 1.0:
        # logic: 30% cơ hội kích hoạt tương tác môi trường.
        if roll_chance(0.3):
            slow_print(f"{BRIGHT_YELLOW}[TƯƠNG TÁC] Lửa gặp hơi ẩm tạo ra một làn hơi nước dày đặc!{RESET}")
            apply_status_effect(target, 'blind', 2, owner=actor)
            # note: Áp dụng hiệu ứng Mù cho mục tiêu chính và tất cả các summon của nó.
            for summon in target.get('summons', []):
                apply_status_effect(summon, 'blind', 2, owner=actor)
                apply_status_effect(summon, 'blind', 2, owner=actor, actor_type=details.get('actor_type', 'PLAYER'))
            return True
    return False

def _check_and_trigger_combos(actor, target, current_action, details):
    # note: Kiểm tra lịch sử kỹ năng của người chơi và kích hoạt combo nếu các điều kiện phù hợp.
    # logic: Combo chỉ dành cho người chơi.
    if details['actor_type'] != 'PLAYER':
        return

    skill_history_list = list(actor['skill_history'])
    # logic: Nếu không có kỹ năng nào trong lịch sử, không thể tạo combo.
    if not skill_history_list:
        return
    
    # logic: Lấy kỹ năng được sử dụng ngay trước đó để kiểm tra combo.
    previous_skill = skill_history_list[-1]
    
    combo_data = None
    for combo in SKILL_COMBOS:
        required_skills = combo['combo_from']
        if required_skills == [previous_skill, current_action]:
            combo_data = combo
            break

    if combo_data:
        combo_handler = get_handler(combo_data['effect'])
        if combo_handler:
            slow_print(f"{BRIGHT_MAGENTA}{ITALIC}*** {combo_data['name'].upper()}! ***{RESET}")
            combo_handler(actor, target, combo_data, details)
            # logic: Trả về True để báo hiệu combo đã được kích hoạt thành công.
            return True

def execute_action(actor, target, action, region, actor_type='PLAYER', details={}):
    # note: Thực hiện một hành động (kỹ năng) bằng cách sử dụng bảng điều phối để tìm và gọi hàm xử lý tương ứng.
    from data.skills import SKILLS_DICT
    from player.classes import gain_skill_xp
    from combat.combat_utils import _handle_resource_consumption

    color = BRIGHT_GREEN if actor_type == 'PLAYER' else (BRIGHT_RED if actor_type == 'MONSTER' else BRIGHT_CYAN)
    prefix = f"{color}[{actor_type}]{RESET}"
    
    handler = get_handler(action)

    skill_data = SKILLS_DICT.get(action, {})
    skill_type = skill_data.get('type', 'damage')

    # logic: Kỹ năng bị động không có handler thực thi trực tiếp; chúng được xử lý bởi các cơ chế khác trong game.
    if skill_type == 'passive':
        return

    # logic: Nếu không tìm thấy handler cụ thể cho kỹ năng, gán một handler mặc định dựa trên loại kỹ năng.
    if not handler:
        if skill_type == 'debuff':
            handler = generic_skills._handle_skill_debuff
        elif skill_type == 'buff':
            handler = generic_skills._handle_skill_buff
        elif skill_type == 'heal':
            handler = cleric._handle_healing_skill
        elif skill_type == 'summon':
            handler = summon._handle_skill_trieu_hoi_linh_thu
        elif 'detonates_effect' in skill_data: # logic: Xử lý kỹ năng kích nổ debuff.
            handler = _handle_detonate_debuff
        else:
            handler = core._handle_attack # logic: Mặc định sử dụng handler tấn công cơ bản.

    # logic: Nếu kỹ năng vẫn không có handler nào được gán (không có handler cụ thể và không thuộc loại chung), báo lỗi.
    if not handler:
        slow_print(f"{prefix} {BRIGHT_RED}Lỗi: Kỹ năng '{action}' không có handler được đăng ký hoặc handler chung!{RESET}")
        return

    # logic: Chuẩn bị một từ điển chứa các thông tin chi tiết cần thiết để truyền vào handler kỹ năng.
    used_skill_obj = next((s for s in actor.get('skills', []) if isinstance(s, dict) and s.get('name') == action), None)
    skill_level = used_skill_obj['level'] if used_skill_obj else 1
    
    details_to_pass = {
        'action': action,
        'actor_type': actor_type,
        'prefix': prefix,
        'color': color,
        'skill_level': skill_level,
        'region': region, # logic: Truyền thông tin vùng để xử lý tương tác môi trường.
        'all_targets': [p for p in [target] + target.get('summons', []) if p != target and p['hp'] > 0] # logic: Bao gồm danh sách các mục tiêu phụ cho kỹ năng diện rộng (AoE).
    }
    # logic: Nhận quyết định về nguyên tố từ AI (nếu có) và truyền vào details.
    if 'chosen_element_for_flow' in details:
        details_to_pass['chosen_element_for_flow'] = details['chosen_element_for_flow']

    # logic: Combo có thể thêm các phần thưởng bổ sung vào details_to_pass (ví dụ: armor_penetration_bonus).
    if actor_type == 'PLAYER' and action != 'attack':
        _check_and_trigger_combos(actor, target, action, details_to_pass)

    skill_data = SKILLS_DICT.get(action, {})
    skill_type = skill_data.get('type', 'damage') # logic: Mặc định loại kỹ năng là 'damage' nếu không được chỉ định.
    base_dmg = 0 # logic: Khởi tạo sát thương cơ bản.


    # logic: Tính toán sát thương cơ bản chỉ khi kỹ năng thuộc loại gây sát thương.
    if skill_type in ['damage', 'attack', 'magic', 'ultimate']:
        # thuật toán: Xác định sức mạnh cơ bản (base power) của người dùng dựa trên class và thuộc tính.
        base_power = actor.get('attack', 0) # logic: Mặc định sức mạnh cơ bản là chỉ số tấn công (attack).
        actor_class = actor.get('class', '')

        # logic: Điều chỉnh sức mạnh cơ bản cho các lớp nhân vật đặc biệt.
        if 'Pháp sư' in actor_class:
            # note: Sức mạnh tấn công của Pháp sư sẽ được khuếch đại bởi 'magic_amplification' sau.
            pass
        elif 'Triệu hồi sư' in actor_class:
            # note: Đòn đánh thường của Triệu hồi sư nhận sức mạnh từ 'summoning_power'.
            base_power = actor.get('summoning_power', 0)
        elif 'Mục sư' in actor_class:
            # note: Đòn đánh của Mục sư có thể được tăng sức mạnh bởi 'Divinity'.
            pass

        # logic: Đảm bảo sức mạnh tối thiểu để tránh sát thương bằng 0.
        if base_power <= 0:
            base_dmg = 1
        else:
            # thuật toán: Áp dụng các hệ số nhân (multipliers) dựa trên class để tính toán sức mạnh cuối cùng.
            final_power = base_power
            if 'Pháp sư' in actor_class:
                final_power *= actor.get('magic_amplification', 1.0)
            elif 'Triệu hồi sư' in actor_class:
                # logic: 'Pact Strength' tăng sức mạnh cho kỹ năng và đòn đánh thường (50% hiệu quả cho đòn đánh thường).
                final_power *= (1.0 + (actor.get('pact_strength', 1.0) - 1.0) * 0.5)
            elif 'Mục sư' in actor_class:
                # logic: 'Divinity' tăng sức mạnh cho đòn đánh (70% hiệu quả).
                final_power *= (1.0 + (actor.get('divinity', 1.0) - 1.0) * 0.7)
            
            # thuật toán: Tính toán sát thương tổng thể có tính đến phòng thủ và xuyên giáp của mục tiêu.
            target_defense_effective = target.get('defense', 0)
            if 'defend' in target.get('status', {}):
                target_defense_effective *= 2
                slow_print(f"   -> {BRIGHT_YELLOW}{target['name']} đang phòng thủ, sát thương giảm đi!{RESET}")

            armor_pen_bonus = details_to_pass.get('temp_bonuses', {}).get('armor_penetration_bonus', 0)
            armor_pen = clamp(actor.get('armor_penetration', 0) + armor_pen_bonus, 0, 1)
            target_defense_after_pen = target_defense_effective * (1 - armor_pen)
            
            # thuật toán: Công thức sát thương: Damage = Power * 50 / (50 + Defense)
            base_dmg_raw = final_power * 50 / (50 + target_defense_after_pen)
            
            base_dmg = max(1, int(round(base_dmg_raw)))

        # logic: Sát thương cơ bản được áp dụng mặc định, các handler kỹ năng có thể ghi đè hoặc bổ sung.    # logic: Xử lý tiêu thụ tài nguyên (Mana, Nộ, Tập trung, v.v.) và tạo tài nguyên sau khi sử dụng kỹ năng.
    # logic: Kiểm tra chi phí mana và giảm mana cho Pháp sư.
    # logic: Trả về True nếu không đủ tài nguyên để thực hiện kỹ năng.
    if _handle_resource_consumption(actor, skill_data, details_to_pass):
        return

    # logic: Gọi hàm xử lý kỹ năng tương ứng. Handler có thể tập trung vào các hiệu ứng đặc biệt, buff/debuff.
    # logic: base_dmg được truyền vào để handler có thể dùng làm cơ sở cho các phép tính sát thương bổ sung.
    handler(actor, target, base_dmg, details_to_pass)

    # logic: Cơ chế nội tại "Trí Tuệ Cổ Thuật" của Pháp sư: hồi mana nếu kỹ năng gây sát thương.
    if actor_type == 'PLAYER' and 'Pháp sư' in actor.get('class', ''):
        if any(s.get('name') == 'Trí Tuệ Cổ Thuật' for s in actor.get('skills', [])):
            if skill_type in ['damage', 'attack', 'magic']:
                gain_resource(actor, 'mana', 5, color=BRIGHT_BLUE)

    # logic: Cơ chế tạo Nộ của Chiến binh: tạo Nộ khi gây và nhận sát thương.
    final_damage_dealt = details_to_pass.get('final_damage', 0)
    if final_damage_dealt > 0:
        if 'Chiến binh' in actor.get('class', ''):
            # logic: Tạo Nộ dựa trên sát thương gây ra.
            rage_gain_on_deal = clamp(int(final_damage_dealt / 10), 1, 15)
            gain_resource(actor, 'rage', rage_gain_on_deal)
        if 'Chiến binh' in target.get('class', ''):
            # logic: Tạo Nộ dựa trên phần trăm máu mất của mục tiêu.
            rage_gain_on_take = int((final_damage_dealt / target['max_hp']) * 100)
            gain_resource(target, 'rage', rage_gain_on_take)
    # logic: Cơ chế "Phản Ứng Cổ Ngữ" của Chiến Binh Cổ Ngữ: tạo điểm Cổ Ngữ khi né đòn.
    elif details_to_pass.get('evaded'):
        if 'Chiến Binh Cổ Ngữ' in target.get('class', ''):
            slow_print(f"   -> {BRIGHT_CYAN}[PHẢN ỨNG CỔ NGỮ] {target['name']} né đòn và khắc 1 Cổ Ngữ!{RESET}")
            gain_resource(target, 'rune_points', 1)

    # logic: Xử lý tiêu thụ hiệu ứng "Điểm Yếu Lộ Rõ" sau khi kỹ năng tấn công được sử dụng.
    if actor_type == 'PLAYER' and 'weak_point_exposed' in actor.get('status', {}):
        if skill_type in ['attack', 'damage', 'magic']:
            del actor['status']['weak_point_exposed']

    # logic: Tự động áp dụng hiệu ứng trạng thái nếu được định nghĩa trong skill_data.
    if 'applies_effect' in skill_data:
        effect_data = skill_data['applies_effect']
        effect_target = actor if effect_data.get('target') == 'self' else target
        # logic: Chuẩn bị custom_data để truyền vào hàm apply_status_effect.
        custom_data_for_effect = {}
        if 'magnitude' in effect_data:
            custom_data_for_effect['magnitude'] = effect_data['magnitude']
        apply_status_effect(effect_target, effect_data['name'], effect_data['duration'], owner=actor, custom_data=custom_data_for_effect)

    # logic: Xử lý cooldown của kỹ năng sau khi thực hiện hành động.
    if 'cooldown' in skill_data:
        base_cooldown = skill_data['cooldown']
        reduction_percent = actor.get('cooldown_reduction', 0)
        # logic: Tính toán thời gian cooldown cuối cùng, đảm bảo không âm.
        cooldown_duration = max(0, int(base_cooldown * (1 - reduction_percent)))
        actor['skill_cooldowns'][action] = cooldown_duration + 1
    
    # logic: Các cơ chế chung sau khi thực thi kỹ năng, áp dụng cho người chơi và không phải đòn đánh thường.
    if actor_type == 'PLAYER' and action != 'attack':
        actor['skill_history'].append(action)
        # logic: Cơ chế "Nhìn Thấu Điểm Yếu" của Sát Thủ: có cơ hội áp dụng hiệu ứng 'weak_point_exposed'.
        if 'Sát thủ' in actor.get('class', '') and roll_chance(0.25):
            if any(s.get('name') == 'Nhìn Thấu Điểm Yếu' for s in actor.get('skills', [])):
                # note: Buff tồn tại 2 lượt để đảm bảo hiệu quả cho lượt tiếp theo.
                apply_status_effect(actor, 'weak_point_exposed', 2, owner=actor)

    # logic: Cơ chế "Nắm Bắt Thời Cơ" của Sát Thủ: đòn chí mạng tạo Điểm Combo.
    if actor_type == 'PLAYER' and 'Sát thủ' in actor.get('class', '') and details_to_pass.get('crit_hit', True):
        slow_print(f"   -> {BRIGHT_YELLOW}[NẮM BẮT THỜI CƠ] Đòn chí mạng giúp {actor['name']} nhận 1 Điểm Combo!{RESET}")
        gain_resource(actor, 'combo_points', 1)

    # logic: Cơ chế "Khắc Cổ Ngữ" của Chiến Binh Cổ Ngữ: tạo điểm Cổ Ngữ khi tấn công.
    if actor_type == 'PLAYER' and 'Chiến Binh Cổ Ngữ' in actor.get('class', '') and action == 'attack':
        stacks_to_gain = 1
        if roll_chance((actor.get('rune_charge_speed', 1.0) - 1.0) * 0.5): stacks_to_gain = 2
        current_points = actor.get('rune_points', 0)
        max_stacks = 5
        if current_points < max_stacks:
            actor['rune_points'] = clamp(current_points + stacks_to_gain, 0, max_stacks)
            slow_print(f"{prefix} {BRIGHT_CYAN}{actor['name']} khắc {stacks_to_gain} Cổ Ngữ khi tấn công! (Hiện có: {actor['rune_points']}){RESET}")

    # logic: Xử lý tăng kinh nghiệm cho kỹ năng sau khi thực hiện.
    if actor_type == 'PLAYER' and used_skill_obj:
        gain_skill_xp(actor, action, 1) # Sử dụng hàm tập trung mới