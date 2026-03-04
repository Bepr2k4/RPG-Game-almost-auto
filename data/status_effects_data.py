# d:\testSomething\data\status_effects_data.py

"""
Cơ sở dữ liệu tập trung cho tất cả các hiệu ứng trạng thái trong game.

Cấu trúc:
'effect_id': {
    'name': 'Tên hiển thị',
    'type': 'dot' (damage over time), 'stat_mod' (thay đổi chỉ số), 'control' (khống chế), 'special'
    'stackable': True/False (có cộng dồn không),
    'on_apply_message': "Thông báo khi áp dụng",
    'on_process_message': "Thông báo khi xử lý mỗi lượt",
    'on_expire_message': "Thông báo khi hết hạn",
    
    # Thuộc tính cho từng loại
    'dot_value': 0.05, # (cho type 'dot') % máu tối đa mỗi lượt
    'stat_mods': {'attack': {'multiplier': 0.8}}, # (cho type 'stat_mod')
    'control_effect': 'stun', # (cho type 'control')
}
"""

STATUS_EFFECTS_DATA = {
    # Debuffs
    'bleeding': {
        'name': 'Chảy máu', 'type': 'dot', 'stackable': True, 'max_stacks': 5,
        'dot_value': 0.05,
        'on_apply_message': "{target_name} bị thêm một vết thương Chảy Máu ({stacks} cộng dồn)!",
        'on_process_message': "{target_name} bị chảy máu ({stacks} cộng dồn), mất {damage} HP!"
    },
    'burn': {
        'name': 'Bỏng', 'type': 'dot', 'stackable': False,
        'dot_value': 0.03,
        'on_process_message': "{target_name} bị thiêu đốt, mất {damage} HP!"
    },
    'decay': {
        'name': 'Phân rã', 'type': 'dot', 'stackable': False,
        'dot_value': 0.02,
        'on_process_message': "{target_name} đang phân rã, mất {damage} HP!"
    },
    'shadow_curse': {
        'name': 'Ám Ảnh Hư Không', 'type': 'dot', 'stackable': False,
        'dot_value': 0.02,
        'on_process_message': "{target_name} bị Ám Ảnh, mất {damage} HP!"
    },
    'poison': {
        'name': 'Trúng độc', 'type': 'dot', 'stackable': True, # Độc có thể cộng dồn
        'dot_value': 0.04,
        'on_process_message': "{target_name} bị trúng độc, mất {damage} HP!"
    },
    'stun': {
        'name': 'Choáng', 'type': 'control', 'stackable': False,
        'on_process_message': "{target_name} bị choáng và mất lượt!"
    },
    'silence': {
        'name': 'Câm Lặng', 'type': 'control', 'stackable': False,
        'on_apply_message': "{target_name} bị câm lặng, không thể sử dụng kỹ năng!",
        'on_process_message': "{target_name} đang bị câm lặng!"
    },
    'weakened': {
        'name': 'Suy yếu', 'type': 'stat_mod', 'stackable': True, 'max_stacks': 3,
        # Mỗi stack giảm 15% phòng thủ
        'stat_mods': {'defense': {'multiplier': 0.85}}, 
        'on_apply_message': "Phòng thủ của {target_name} bị suy yếu thêm! ({stacks} cộng dồn)"
    },
    'self_def_down': {
        'name': 'Phòng Thủ Giảm Sút', 'type': 'stat_mod', 'stackable': False,
        'stat_mods': {'defense': {'multiplier': 0.8}}, # Giảm 20% phòng thủ
        'on_apply_message': "{target_name} trở nên liều lĩnh, phòng thủ bị giảm sút!"
    },
    'berserk': {
        'name': 'Cuồng Nộ', 'type': 'stat_mod', 'stackable': False,
        'stat_mods': {'attack': {'multiplier': 2.0}, 'defense': {'multiplier': 0.75}}, # +100% ATK, -25% DEF
        'on_apply_message': "{target_name} gầm lên một tiếng, rơi vào trạng thái CUỒNG NỘ!",
        'on_expire_message': "{target_name} đã bình tĩnh lại, trạng thái Cuồng Nộ kết thúc."
    },
    # Buffs
    'defensive_stance': {
        'name': 'Tư Thế Phòng Thủ', 'type': 'stat_mod', 'stackable': False,
        'stat_mods': {'defense': {'multiplier': 1.8}, 'attack': {'multiplier': 0.5}},
        'on_apply_message': "{target_name} vào thế thủ, phòng thủ tăng vọt nhưng tấn công giảm sút!"
    },
    'counter_stance': {
        'name': 'Khiên Phản Công', 'type': 'special', 'stackable': False,
        'on_apply_message': "{target_name} vào thế phản công, sẵn sàng đáp trả!"
    },
    'evasion_boost': {
        'name': 'Né Tránh Cường Hóa', 'type': 'stat_mod', 'stackable': False,
        'stat_mods': {'evasion': {'add': 0.7}}, # Cộng thêm 70% né tránh
        'on_apply_message': "Thân hình của {target_name} trở nên mờ ảo, tăng mạnh né tránh!"
    },
    'crit_boost': {
        'name': 'Chí Mạng Cường Hóa', 'type': 'stat_mod', 'stackable': False,
        'stat_mods': {'crit': {'add': 0.2}}, # Cộng thêm 20% tỉ lệ chí mạng
        'on_apply_message': "Sát khí của {target_name} tăng vọt, tăng tỉ lệ chí mạng!"
    },
    'regen': {
        'name': 'Hồi Phục', 'type': 'dot', 'stackable': False, # Về bản chất là "DoT" nhưng là hồi máu
        'dot_value': -0.05, # Giá trị âm để hồi máu
        'on_process_message': "{target_name} được hồi phục, nhận lại {damage} HP!"
    },
    'marked': {
        'name': 'Bị Đánh Dấu', 'type': 'stat_mod', 'stackable': False,
        'stat_mods': {'defense': {'multiplier': 0.85}}, # Giảm 15% phòng thủ
        'on_apply_message': "Điểm yếu của {target_name} đã bị lộ!",
        'on_expire_message': "Dấu ấn trên người {target_name} đã mờ đi."
    },
    'taunted': {
        'name': 'Bị Khiêu Khích', 'type': 'control', 'stackable': False,
        'on_apply_message': "{target_name} bị khiêu khích bởi {owner_name}!",
        'requires_owner': True
    },
    'blind': {
        'name': 'Mù', 'type': 'control', 'stackable': False,
        'on_apply_message': "Tầm nhìn của {target_name} bị che khuất!"
    },
    'armor_shredded': {
        'name': 'Giáp Bị Phá', 'type': 'stat_mod', 'stackable': False,
        'stat_mods': {'defense': {'multiplier': 0.7}}, # Giảm 30% phòng thủ
        'on_apply_message': "Giáp của {target_name} đã bị phá vỡ!"
    },
    'healing_block': {
        'name': 'Chặn Hồi Máu', 'type': 'special', 'stackable': False,
        'on_apply_message': "{target_name} không thể hồi máu!"
    },
    'slowed': {
        'name': 'Làm Chậm', 'type': 'stat_mod', 'stackable': False,
        'stat_mods': {'evasion': {'multiplier': 0.5}}, # Giảm 50% né tránh
        'on_apply_message': "Tốc độ của {target_name} đã bị giảm sút!"
    },
    'def_up': {
        'name': 'Phòng Thủ Tăng Cường', 'type': 'stat_mod', 'stackable': False,
        'stat_mods': {'defense': {'multiplier': 1.3}}, # Tăng 30% phòng thủ
        'on_apply_message': "Phòng thủ của {target_name} được gia cố!"
    },
    'atk_up': {
        'name': 'Tấn Công Tăng Cường', 'type': 'stat_mod', 'stackable': True, 'max_stacks': 3,
        # Mỗi stack tăng 15% tấn công, tối đa 3 stack = 45%
        'stat_mods': {'attack': {'multiplier': 1.15}},
        'on_apply_message': "Sức tấn công của {target_name} tiếp tục bùng nổ! ({stacks} cộng dồn)"
    },
    'life_steal': {
        'name': 'Hút Máu', 'type': 'special', 'stackable': False,
        'on_apply_message': "{target_name} cảm thấy sinh lực bị hút đi!" # Hiệu ứng này được xử lý trực tiếp trong skill handler
    },
    'paralyze': {
        'name': 'Tê Liệt', 'type': 'control', 'stackable': False,
        'on_process_message': "{target_name} bị tê liệt và không thể cử động!"
    },
    'stealth': {
        'name': 'Tàng Hình', 'type': 'special', 'stackable': False,
        'on_apply_message': "{target_name} hòa mình vào bóng tối!"
    },
    'weak_point_exposed': {
        'name': 'Điểm Yếu Lộ Rõ', 'type': 'buff', 'stackable': False,
        'on_apply_message': "{target_name} đã nhìn thấu điểm yếu của đối phương, đòn đánh tiếp theo sẽ hiểm hóc hơn!",
        'on_expire_message': "Cơ hội tấn công điểm yếu đã qua đi."
    },
    'blessed': {
        'name': 'Được Ban Phước', 'type': 'stat_mod', 'stackable': False,
        'stat_mods': {'attack': {'multiplier': 1.1}, 'defense': {'multiplier': 1.1}}, # Tăng 10% ATK và DEF
        'on_apply_message': "{target_name} được ban phước, chỉ số được tăng cường!"
    },
    'empowered': {
        'name': 'Được Cường Hóa', 'type': 'stat_mod', 'stackable': False,
        'stat_mods': {'attack': {'multiplier': 1.3}, 'max_hp': {'multiplier': 1.2}}, # Tăng 30% ATK và 20% Max HP
        'on_apply_message': "{target_name} được cường hóa, trở nên mạnh mẽ hơn!"
    },
    'marked_by_summoner': {
        'name': 'Bị Đánh Dấu (Triệu Hồi Sư)', 'type': 'special', 'stackable': False,
        'on_apply_message': "Linh thú sẽ ưu tiên tấn công {target_name}!",
        'on_expire_message': "Dấu ấn của Triệu Hồi Sư trên người {target_name} đã mờ đi."
    },
    'light_shield_cooldown': {
        'name': 'Hồi chiêu Khiên Ánh Sáng', 'type': 'special', 'stackable': False,
        'show_apply_message': False
    },
    'defensive_stance_cooldown': {
        'name': 'Hồi chiêu Tư Thế Phòng Thủ', 'type': 'special', 'stackable': False,
        'show_apply_message': False
    },    
    # Hiệu ứng của Boss
    'lifesteal': {
        'name': 'Hút Năng Lượng', 'type': 'special', 'stackable': False,
        'on_apply_message': "{target_name} cảm thấy sinh lực bị hút đi!"
    },
    'marked_target': {
        'name': 'Lời Nguyền Tận Thế', 'type': 'special', 'stackable': False,
        'on_apply_message': "{target_name} bị đánh dấu bởi một lời nguyền chết chóc!",
        'on_process_message': "Lời nguyền trên người {target_name} đang trở nên bất ổn...",
        'on_expire_message': "Lời nguyền trên người {target_name} phát nổ!"
    },
    'dispel': {
        'name': 'Phá Vỡ', 'type': 'special', 'stackable': False,
        'on_apply_message': "Các hiệu ứng có lợi trên người {target_name} đã bị phá vỡ!"
    },
    'armor_shred': { # Hiệu ứng từ Chạm Ăn Mòn
        'name': 'Giáp Bị Ăn Mòn', 'type': 'stat_mod', 'stackable': False,
        'stat_mods': {'defense': {'multiplier': 0.7}}, # Giảm 30% phòng thủ
        'on_apply_message': "Giáp của {target_name} bị ăn mòn!"
    },
    # Hiệu ứng Huyết Thống
    'blood_mark': {
        'name': 'Huyết Lệ', 'type': 'stat_mod', 'stackable': False,
        'stat_mods': {'defense': {'multiplier': 0.9}}, # Giảm 10% phòng thủ
        'on_apply_message': "{target_name} bị đánh dấu bởi Huyết Lệ, trở nên yếu ớt hơn!"
    },
    'damage_reflection': {
        'name': 'Máu Thù Hận', 'type': 'special', 'stackable': False,
        'on_apply_message': "{target_name} được bao bọc bởi hào quang thù hận!"
    },
    'arcane_explosion': {
        'name': 'Dòng Chảy Bí Ẩn', 'type': 'special', 'stackable': False,
        'on_apply_message': "Năng lượng bí ẩn đang tuôn chảy quanh {target_name}!"
    },
    'summon_revive': {
        'name': 'Giao Ước Bất Diệt', 'type': 'special', 'stackable': False,
        'on_apply_message': "Một giao ước cổ xưa bảo vệ các linh thú của {target_name}."
    },
    'runic_detonation': {
        'name': 'Cổ Ngữ Huyết Thệ', 'type': 'special', 'stackable': False,
        'on_apply_message': "Các Cổ Ngữ của {target_name} trở nên bất ổn và mạnh mẽ hơn."
    },
    'revive_unlimited': {
        'name': 'Hồi Sinh Vĩnh Cửu', 'type': 'special', 'stackable': False,
        'on_apply_message': "{target_name} được ban cho khả năng tái sinh từ cõi chết."
    },
    'blood_mark': {
        'name': 'Huyết Lệ', 'type': 'stat_mod', 'stackable': False,
        'stat_mods': {'defense': {'multiplier': 0.9}}, # Giảm 10% phòng thủ
        'on_apply_message': "{target_name} bị đánh dấu bởi Huyết Lệ, trở nên yếu ớt hơn!",
        'on_expire_message': "Dấu ấn Huyết Lệ trên người {target_name} đã mờ đi."
    },
    # Hiệu ứng có logic đặc biệt
    'damage_shield': {
        'name': 'Khiên Hấp Thụ', 'type': 'special', 'stackable': False,
        'accumulate_value': True, # Báo hiệu rằng giá trị sẽ được cộng dồn
        'value_key': 'amount',
        'on_apply_message': "{target_name} nhận được một tấm khiên hấp thụ {amount} sát thương!"
    },
    'exp_boost': {
        'name': 'Tăng EXP', 'type': 'special', 'stackable': False,
        'value_key': 'value',
        'on_apply_message': "{target_name} nhận được hiệu ứng tăng {value:.0%} EXP trong {turns} lượt!"
    },
    'energy_shield': {
        'name': 'Khiên Năng Lượng', 'type': 'special', 'stackable': False,
        'accumulate_value': True, # Có thể cộng dồn giá trị khiên
        'value_key': 'amount',
        'on_apply_message': "{target_name} tạo ra một Khiên Năng Lượng hấp thụ {amount} sát thương!"
    },

    # Thêm các hiệu ứng khác vào đây...
}