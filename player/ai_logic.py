"""
Module này chứa "bộ não" cho AI, định nghĩa các quy tắc,
trọng số và ưu tiên hành động cho từng lớp nhân vật.
"""

CLASS_AI_LOGIC = {
    'Cung Thủ': {
        # Các tình huống được sắp xếp theo mức độ ưu tiên kiểm tra
        'situations': {
            # Nếu máu dưới 30%, ưu tiên sống sót
            # Nếu có nhiều điểm Tập Trung, ưu tiên xả sát thương
            'high_focus': lambda p, a, e: p.get('focus_points', 0) >= 3,
            'low_hp': lambda p, a, e: p.get('hp_percentage', 1.0) < 0.3,
            # Nếu có 3 kẻ địch trở lên, ưu tiên kỹ năng diện rộng
            'many_enemies': lambda p, a, e: len(e) >= 3,
            # Nếu đang đánh boss (ví dụ: kẻ địch duy nhất và có nhiều máu)
            'boss_fight': lambda p, a, e: len(e) == 1 and e[0].get('is_boss', False),
        },
        # Thứ tự ưu tiên các loại kỹ năng cho từng tình huống
        'skill_priorities': {
            'high_focus':   ['SingleTargetDamage_HighCost', 'MultiTargetDamage', 'SingleTargetDamage'],
            'low_hp':       ['Escape', 'DefensiveBuff', 'SingleTargetDamage'],
            'many_enemies': ['MultiTargetDamage', 'Debuff', 'SingleTargetDamage'],
            'boss_fight':   ['BloodlineSkill', 'Debuff', 'SelfBuff', 'SingleTargetDamage_HighCost', 'SingleTargetDamage'],
            'default':      ['BloodlineSkill', 'SingleTargetDamage', 'SelfBuff', 'MultiTargetDamage', 'Debuff']
        }
    },
    'Chiến binh': {
        'situations': {
            'ally_in_danger': lambda p, a, e: any(ally.get('hp_percentage', 1.0) < 0.4 for ally in a),
            'low_hp': lambda p, a, e: p.get('hp_percentage', 1.0) < 0.5,
        },
        'skill_priorities': {
            'ally_in_danger': ['Taunt', 'GuardAlly', 'DefensiveBuff'],
            'low_hp':         ['BloodlineSkill', 'DefensiveBuff', 'Taunt', 'SingleTargetDamage'],
            'default':        ['BloodlineSkill', 'Taunt', 'SingleTargetDamage', 'DefensiveBuff', 'Debuff']
        }
    },
    'Pháp sư': {
        'situations': {
            'high_mana_many_enemies': lambda p, a, e: p.get('mana', 0) / p.get('max_mana', 1) > 0.6 and len(e) >= 3, # Đủ mana và nhiều địch
            'many_enemies': lambda p, a, e: len(e) >= 3,
            'low_hp': lambda p, a, e: p.get('hp_percentage', 1.0) < 0.4,
        },
        'skill_priorities': {
            'high_mana_many_enemies': ['MultiTargetDamage', 'SingleTargetDamage_HighCost', 'Debuff'],
            'many_enemies': ['SingleTargetDamage', 'Debuff'], # Nếu ít mana, dùng skill đơn mục tiêu
            'low_hp':       ['Escape', 'DefensiveBuff', 'SingleTargetDamage'],
            'default':      ['BloodlineSkill', 'SelfBuff', 'SingleTargetDamage_HighCost', 'SingleTargetDamage']
        }
    },
    'Sát thủ': {
        'situations': {
            'high_combo_points': lambda p, a, e: p.get('combo_points', 0) >= 4, # Có 4-5 điểm combo
            'target_low_hp': lambda p, a, e: any(enemy.get('hp_percentage', 1.0) < 0.4 for enemy in e),
            'low_hp': lambda p, a, e: p.get('hp_percentage', 1.0) < 0.3,
        },
        'skill_priorities': {
            'high_combo_points': ['ComboFinisher', 'SingleTargetDamage_HighCost'], # Ưu tiên xả combo
            'target_low_hp': ['Đoạt Mệnh', 'ComboFinisher', 'SingleTargetDamage_HighCost'], # Thêm Đoạt Mệnh
            'low_hp':        ['Escape', 'DefensiveBuff'],
            'default':       ['BloodlineSkill', 'ComboSetup', 'SelfBuff', 'SingleTargetDamage']
        }
    },
    'Mục sư': {
        'situations': {
            'high_faith': lambda p, a, e: p.get('faith', 0) >= 50, # Đủ Niềm Tin cho các kỹ năng mạnh
            'ally_in_danger': lambda p, a, e: any(ally.get('hp_percentage', 1.0) < 0.5 for ally in a) or p.get('hp_percentage', 1.0) < 0.5,
            'low_hp': lambda p, a, e: p.get('hp_percentage', 1.0) < 0.7,
        },
        'skill_priorities': {
            'high_faith': ['SingleTargetDamage_HighCost', 'Heal'], # Ưu tiên dùng kỹ năng tốn Faith
            'ally_in_danger': ['Heal', 'DefensiveBuff'],
            'low_hp':         ['Heal', 'DefensiveBuff'],
            'default':        ['BloodlineSkill', 'Buff', 'Debuff', 'SingleTargetDamage']
        }
    },
    'Triệu hồi sư': {
        'situations': {
            'no_summons': lambda p, a, e: len(p.get('summons', [])) == 0,
            'has_summons_no_buff': lambda p, a, e: len(p.get('summons', [])) > 0 and not any('buffed' in s.get('status', {}) for s in p.get('summons', [])),
            'full_summons': lambda p, a, e: len(p.get('summons', [])) >= 2, # Có 2 linh thú trở lên
            'summons_hurt': lambda p, a, e: any(s.get('hp_percentage', 1.0) < 0.6 for s in p.get('summons', [])),
        },
        'skill_priorities': {
            'no_summons':   ['Summon', 'SelfBuff', 'SingleTargetDamage'], # Khi không có đệ, ưu tiên gọi đệ hoặc tự buff/tấn công
            'has_summons_no_buff': ['Buff', 'Command', 'Debuff', 'SingleTargetDamage'], # Khi có đệ nhưng chưa buff, ưu tiên buff (Linh Thú Cuồng Nộ)
            'full_summons': ['Command', 'Buff', 'Debuff', 'SingleTargetDamage'], # Ưu tiên ra lệnh khi có nhiều đệ
            'summons_hurt': ['Heal', 'Summon'], # Ưu tiên hồi máu hoặc gọi lại đệ đã chết
            'default':      ['BloodlineSkill', 'Summon', 'Debuff', 'SingleTargetDamage'] # Trạng thái mặc định, không ưu tiên buff nữa
        }
    },
    'Nhà Nguyền Rủa': {
        'situations': {
            # Tình huống 1: Kẻ địch đã bị suy yếu nặng, đây là lúc để kích nổ!
            'target_is_vulnerable': lambda p, a, e: any(enemy.get('status', {}).get('weakened', {}).get('stacks', 0) >= 2 for enemy in e),
            # Tình huống 2: Kẻ địch chưa bị suy yếu, cần phải áp dụng lời nguyền.
            'target_not_weakened': lambda p, a, e: any('weakened' not in enemy.get('status', {}) for enemy in e),
        },
        'skill_priorities': {
            # Ưu tiên tuyệt đối 'Kích Nổ Suy Yếu' khi mục tiêu đã có đủ cộng dồn.
            'target_is_vulnerable':   ['Kích Nổ Suy Yếu', 'Bùng Nổ Nguyền Rủa', 'Nguyền Rủa Chảy Máu', 'attack'],
            # Ưu tiên 'Lời Nguyền Suy Yếu' để bắt đầu tích lũy cộng dồn.
            'target_not_weakened':    ['Lời Nguyền Suy Yếu', 'Nguyền Rủa Chảy Máu', 'Nguyền Rủa Phân Rã', 'attack'],
            # Mặc định: Tiếp tục duy trì các lời nguyền khác hoặc tấn công.
            'default':                ['Lời Nguyền Suy Yếu', 'Nguyền Rủa Chảy Máu', 'Bùng Nổ Nguyền Rủa', 'attack']
        }
    },
    'Chiến Binh Cổ Ngữ': {
        'situations': {
            'full_runes': lambda p, a, e: p.get('rune_points', 0) >= 4, # Có 4-5 điểm Cổ Ngữ
            'low_hp': lambda p, a, e: p.get('hp_percentage', 1.0) < 0.5,
        },
        'skill_priorities': {
            'full_runes': ['SingleTargetDamage_HighCost', 'MultiTargetDamage'], # Giải phóng cổ ngữ
            'low_hp':     ['DefensiveBuff', 'Escape'],
            'default':    ['BloodlineSkill', 'SelfBuff', 'SingleTargetDamage'] # Tích lũy cổ ngữ
        }
    },
    'Xạ Thủ Tinh Anh': { # Lớp tiến hóa của Cung Thủ
        'situations': {
            # Giữ nguyên hoặc tinh chỉnh các tình huống
            'low_hp': lambda p, a, e: p.get('hp_percentage', 1.0) < 0.3,
            'many_enemies': lambda p, a, e: len(e) >= 3,
            'boss_fight': lambda p, a, e: len(e) == 1 and e[0].get('is_boss', False),
        },
        'skill_priorities': {
            # Ưu tiên các kỹ năng mới và mạnh hơn
            'low_hp':       ['Escape', 'DefensiveBuff', 'SingleTargetDamage'],
            'many_enemies': ['MultiTargetDamage', 'Debuff', 'SingleTargetDamage_HighCost'],
            'boss_fight':   ['BloodlineSkill', 'Debuff', 'SelfBuff', 'EvolvedSkill_SingleTarget', 'SingleTargetDamage_HighCost'],
            'default':      ['BloodlineSkill', 'EvolvedSkill_SingleTarget', 'SingleTargetDamage_HighCost', 'SelfBuff', 'Debuff']
        }
    }
}