# data/skills.py
# Danh sách kỹ năng chung — mọi class đều có thể học hoặc dùng
# Mỗi skill có: name, type, power, effect, element, desc, và optional fields (crit, duration, mp_cost,...)

SKILLS = [
    # --- Kỹ năng Cung Thủ ---
    {
        "name": "Mũi Tên Đánh Dấu", "type": "debuff", "action_type": "quick", "cooldown": 3, "cost": 0,
        "desc": "[ComboSetup] Bắn một mũi tên đặc biệt, đánh dấu 'Điểm Yếu' lên kẻ địch, khiến chúng nhận thêm sát thương từ đòn đánh tiếp theo.",
        "learnable": True, "required_class": ["Cung Thủ"], "skill_type": "ComboSetup", "is_core_skill": True,
        "level_up_bonuses": {
            3: [{"id": "mark_reduce_cd", "desc": "Giảm 1 lượt hồi chiêu.", "type": "reduce_cooldown", "value": 1}],
            5: [{"id": "mark_add_crit", "desc": "Đòn đánh tiếp theo vào mục tiêu bị đánh dấu có thêm 15% tỉ lệ chí mạng.", "type": "add_crit_on_marked", "value": 0.15}]
        },
        "generates": {"resource": "focus_points", "value": 1}, # Mỗi lần dùng sẽ tích 1 điểm Tập Trung
        "applies_effect": {"name": "marked", "duration": 3} # SỬA LỖI: Thêm hiệu ứng đánh dấu
    },
    {
        "name": "Tên Xuyên Phá", "type": "attack", "power": 1.8, "cooldown": 2, "cost": 15,
        "desc": "[ComboFinisher] Một phát bắn cực mạnh, tiêu thụ điểm 'Tập Trung' để tăng sát thương. Gây thêm sát thương lên mục tiêu bị đánh dấu 'Điểm Yếu'.",
        "learnable": True, "required_class": ["Cung Thủ"], "skill_type": "ComboFinisher", "is_core_skill": True,
        "consumes": {"resource": "focus_points", "scaling_type": "damage", "per_point_bonus": 0.25}, # Tăng lên 25% mỗi điểm
        "level_up_bonuses": {
            3: [{"id": "piercing_inc_dmg", "desc": "Tăng 10% sát thương mỗi điểm Tập Trung", "type": "increase_focus_dmg", "value": 0.1}],
            5: [{"id": "piercing_bleed", "desc": "Có 30% cơ hội làm chảy máu mục tiêu khi tiêu thụ 5 điểm Tập Trung", "type": "bleed_on_full_focus", "value": 0.3}]
        }
    },
    {
        "name": "Mưa Tên", "type": "attack", "power": 0.8, "effect": "aoe_damage", "cost": 20,
        "desc": "Bắn một loạt tên lên trời, gây sát thương cho tất cả kẻ địch. Tiêu thụ điểm 'Tập Trung' để tăng sát thương.",
        "learnable": True, "required_class": ["Cung Thủ"], "is_core_skill": True,
        "level_up_bonuses": {
            3: [{"id": "rain_inc_dmg", "desc": "Tăng 5% sát thương mỗi điểm Tập Trung.", "type": "increase_focus_dmg", "value": 0.05}],
            5: [{"id": "rain_add_slow", "desc": "Có 25% cơ hội làm chậm tất cả mục tiêu trúng đòn.", "type": "add_aoe_slow", "value": 0.25}]
        },
        "consumes": {"resource": "focus_points", "scaling_type": "damage", "per_point_bonus": 0.2} # Tăng lên 20% mỗi điểm
    },
    {
        "name": "Cú Nhảy Về Phía Sau", "type": "buff", "power": 0.5, "action_type": "quick", "cooldown": 5, "cost": 10,
        "desc": "Linh hoạt nhảy lùi lại, bắn một mũi tên cản đường và tăng mạnh khả năng né tránh trong 1 lượt.",
        "learnable": True, "required_class": ["Cung Thủ"], "is_core_skill": True,
        "level_up_bonuses": {
            3: [{"id": "jump_reduce_cd", "desc": "Giảm 1 lượt hồi chiêu.", "type": "reduce_cooldown", "value": 1}],
            5: [{"id": "jump_add_stealth", "desc": "Sau khi nhảy, có 30% cơ hội nhận được trạng thái Tàng Hình trong 1 lượt.", "type": "add_stealth_chance", "value": 0.3}]
        },
        "applies_effect": {"name": "evasion_boost", "duration": 1, "target": "self"}
    },
    # --- Kỹ năng Sát thủ ---
    {
        "name": "Liên Hoàn Kích", "type": "attack", "power": 1.2, "cost": 0,
        "desc": "Tấn công nhanh, gây sát thương và tích lũy 1 Điểm Combo.",
        "learnable": True, "required_class": ["Sát thủ"], "is_core_skill": True,
        "generates": {
            "resource": "combo_points", 
            "value": 1
        },
        "level_up_bonuses": {
            3: [{"id": "lienhoankich_crit", "desc": "Tăng 5% tỉ lệ chí mạng", "type": "increase_crit", "value": 0.05}],
            5: [{"id": "lienhoankich_extracombo", "desc": "Có 25% cơ hội tích thêm 1 Điểm Combo", "type": "extra_combo_chance", "value": 0.25}]
        }
    },
    {
        "name": "Kết Liễu", "type": "attack", "power": 1.5, "cooldown": 3, "cost": 25,
        "desc": "Một đòn đánh hiểm hóc nhắm vào điểm yếu, chắc chắn gây chí mạng. Tiêu thụ Điểm Combo để khuếch đại sát thương chí mạng.",
        "learnable": True, "required_class": ["Sát thủ"], "is_core_skill": True,
        "consumes": {
            "resource": "combo_points",
            "scaling_type": "crit_damage",
            "per_point_bonus": 0.4 # Mỗi điểm combo tăng 40% sát thương chí mạng
        },
        "effect": "guaranteed_crit", # Đảm bảo chí mạng
        "level_up_bonuses": {
            3: [{"id": "ketlieu_inc_dmg", "desc": "Tăng 10% sát thương mỗi Điểm Combo", "type": "increase_combo_dmg", "value": 0.1}],
            5: [{"id": "ketlieu_bleed", "desc": "Có 20% cơ hội làm chảy máu mục tiêu", "type": "bleed_chance", "value": 0.2}]
        }
    },
    {
        "name": "Đoạt Mệnh", "type": "attack", "power": 1.8, "cooldown": 5, "cost": 20,
        "desc": "Tấn công chí mạng, gây sát thương lớn hơn khi mục tiêu yếu máu.",
        "learnable": True, "required_class": ["Sát thủ"], "is_core_skill": True,
        "level_up_bonuses": {
            3: [{"id": "doatmenh_threshold", "desc": "Ngưỡng kết liễu tăng lên 45% HP", "type": "increase_execute_threshold", "value": 0.45}],
            5: [{"id": "doatmenh_lifesteal", "desc": "Hồi 10% HP tối đa khi kết liễu thành công", "type": "lifesteal_on_execute", "value": 0.1}]
        }
    },
    {
        "name": "Ám Sát", "type": "attack", "power": 2.5, "effect": "guaranteed_crit", "cooldown": 6, "cost": 40,
        "desc": "Một đòn tấn công chí mạng không thể tránh khỏi, gây sát thương cực lớn.",
        "learnable": True, "required_class": ["Sát thủ"], "is_core_skill": True
    },
    {
        "name": "Bóng Ma Hút Máu", "type": "attack", "power": 2.0, "cost": 30, "cooldown": 4,
        "desc": "[Yêu cầu Tàng Hình] Tấn công bất ngờ, phá vỡ Tàng Hình. Tiêu thụ Điểm Combo để thêm hiệu ứng: (1) Hút máu. (2) Tăng mạnh sát thương. (3) Bỏ qua giáp & Chảy máu.",
        "learnable": True, "required_class": ["Sát thủ"], "is_core_skill": True,
        # Cơ chế mới: Hiệu ứng theo bậc, được xử lý trong handler
        "level_up_bonuses": {
            3: [{"id": "leech_inc_lifesteal", "desc": "Tăng 10% tỉ lệ hút máu.", "type": "increase_lifesteal_ratio", "value": 0.1}],
            5: [{"id": "leech_reset_stealth", "desc": "Nếu kết liễu mục tiêu, có 25% cơ hội hồi lại kỹ năng Ẩn Thân.", "type": "reset_stealth_on_kill", "value": 0.25}]
        },
        "combo_point_effects": {
            "1": {"lifesteal_ratio": 0.3, "desc": "Gây sát thương và hút 30% máu."},
            "2": {"damage_multiplier": 1.5, "desc": "Tăng 50% sát thương."},
            "3": {"armor_penetration": 1.0, "apply_effect": {"name": "bleeding", "duration": 3}, "desc": "Bỏ qua toàn bộ giáp và gây chảy máu."}
        }
    },
    # --- Kỹ năng Chiến binh ---
    {
        "name": "Khiên Kích", "type": "attack", "power": 1.2, "cooldown": 3,
        "desc": "Dùng khiên tấn công, gây sát thương dựa trên cả sức tấn công và phòng thủ. Có thể tiêu thụ Rage để tăng sức mạnh.",
        "learnable": True, "required_class": ["Chiến binh"], "is_core_skill": True,
        "consumes": {"resource": "rage", "cost": 20, "scaling_type": "damage", "bonus": 0.5}, # Tiêu thụ 20 Nộ để tăng 50% sát thương
        "level_up_bonuses": {
            3: [{"id": "shieldbash_inc_power", "desc": "Tăng 20% sát thương khi tiêu thụ Nộ", "type": "increase_power", "value": 0.2}],
            5: [{"id": "shieldbash_inc_stun", "desc": "Tăng 15% tỉ lệ làm choáng", "type": "increase_stun_chance", "value": 0.15}]
        }
    },
    {
        "name": "Gầm Thét Khiêu Khích", "type": "debuff", "action_type": "quick", "cooldown": 4, # Dùng Rage, không tốn mana
        "desc": "Tiêu thụ Rage để khiêu khích kẻ địch, buộc chúng phải tấn công bạn.",
        "learnable": True, "required_class": ["Chiến binh"], "is_core_skill": True,
        "level_up_bonuses": {
            3: [{"id": "taunt_reduce_cost", "desc": "Giảm 10 chi phí Nộ.", "type": "reduce_cost", "value": 10}],
            5: [{"id": "taunt_add_reflect", "desc": "Khi bị khiêu khích, kẻ địch tự nhận 10% sát thương mà chúng gây ra.", "type": "add_reflect_on_taunted", "value": 0.1}]
        },
        "consumes": {"resource": "rage", "cost": 30}
    },
    {
        "name": "Xung Kích Bão Táp", "type": "attack", "power": 1.8, "effect": "stun", "cooldown": 5, # Dùng Rage
        "desc": "Tiến hóa từ Khiên Kích. Tiêu thụ Rage để lao tới tấn công, gây sát thương lớn và có 30% khả năng làm choáng.",
        "learnable": True, "required_class": ["Chiến binh"], "is_core_skill": True,
        "level_up_bonuses": {
            3: [{"id": "xungkich_inc_stun", "desc": "Tăng 15% tỉ lệ làm choáng.", "type": "increase_stun_chance", "value": 0.15}],
            5: [{"id": "xungkich_aoe_stun", "desc": "Nếu làm choáng thành công, có 20% cơ hội làm choáng các kẻ địch khác.", "type": "add_aoe_stun_chance", "value": 0.2}]
        },
        "consumes": {"resource": "rage", "cost": 40, "scaling_type": "effect_chance", "resource_stat": "stun_chance", "bonus": 0.3}
    },
    {
        "name": "Hắc Kiếm", "type": "attack", "power": 1.5, "effect": "life_steal", "cooldown": 4,
        "desc": "Tiến hóa. Vung một thanh kiếm hắc ám, gây sát thương và hút một phần sinh lực.",
        "learnable": True, "required_class": ["Chiến binh"]
    },
    # --- Kỹ năng Triệu hồi sư ---
    {
        "name": "Roi Linh Hồn", "type": "attack", "power": 0.5, "cost": 10,
        "desc": "Quất một chiếc roi năng lượng, gây sát thương dựa trên Sức mạnh Triệu hồi và đánh dấu mục tiêu.",
        "learnable": True, "required_class": ["Triệu hồi sư"], "is_core_skill": True,
        "level_up_bonuses": {
            3: [{"id": "roi_inc_dmg", "desc": "Tăng 20% sát thương cơ bản.", "type": "increase_power", "value": 0.2}],
            5: [{"id": "roi_add_dot", "desc": "Đòn đánh có 30% cơ hội gây hiệu ứng Phân Rã.", "type": "add_effect", "effect": "decay", "duration": 2, "chance": 0.3}]
        }
    },    
    # --- Kỹ năng Chiến Binh Cổ Ngữ ---
    {
        "name": "Giải Phóng Cổ Ngữ", "type": "attack", "power": 1.2, "cooldown": 2, # Dùng Cổ ngữ, không tốn mana
        "desc": "Tiêu thụ các điểm Cổ Ngữ đã tích tụ để giải phóng một vụ nổ năng lượng.",
        "learnable": True, "required_class": ["Chiến Binh Cổ Ngữ"], "is_core_skill": True,
        "consumes": {"resource": "rune_points", "scaling_type": "damage", "per_point_bonus": 0.5},
        "level_up_bonuses": {
            3: [{"id": "runerelease_inc_power", "desc": "Tăng 15% sát thương mỗi điểm Cổ Ngữ", "type": "increase_power", "value": 0.15}],
            5: [{"id": "runerelease_armor_shred", "desc": "Có 50% cơ hội phá giáp kẻ địch khi tiêu thụ 5 điểm Cổ Ngữ", "type": "add_armor_shred", "value": 0.5}]
        }
    },
    {
        "name": "Bùng Nổ Cổ Ngữ", "type": "attack", "power": 0.8, "effect": "aoe_damage", "cooldown": 4, # Dùng Cổ ngữ
        "desc": "Tiến hóa. Tiêu thụ Cổ Ngữ để tạo ra một vụ nổ lan, gây sát thương lên tất cả kẻ địch.",
        "learnable": True, "required_class": ["Chiến Binh Cổ Ngữ"], "is_core_skill": True,
        "consumes": {"resource": "rune_points", "scaling_type": "damage", "per_point_bonus": 0.4}
    },
    # --- Kỹ năng Pháp sư ---
    {
        "name": "Tia Năng Lượng", "type": "magic", "power": 1.1, "element": "arcane", "cost": 0,
        "desc": "Bắn một tia năng lượng bí ẩn, gây sát thương phép cơ bản.",
        "learnable": True, "required_class": ["Pháp sư"], "is_core_skill": True,
        "interacts_with": "elemental_flow" # Báo hiệu kỹ năng này tương tác với Dòng Chảy Nguyên Tố
    },
    {
        "name": "Bão Phép", "type": "magic", "power": 1.2, "effect": "aoe_damage", "element": "arcane", "cooldown": 5, "cost": 40,
        "desc": "Tạo ra một cơn bão năng lượng, gây sát thương lên tất cả kẻ địch.",
        "learnable": True, "required_class": ["Pháp sư"], "is_core_skill": True
    },
    {
        "name": "Khiên Năng Lượng", "type": "buff", "action_type": "quick", "cooldown": 5, "cost": 20,
        "desc": "Tạo ra một lá chắn năng lượng hấp thụ sát thương. Lượng hấp thụ tăng theo cấp độ.",
        "learnable": True, "required_class": ["Pháp sư"], "is_core_skill": True,
        "applies_effect": {"name": "energy_shield", "duration": 3, "target": "self"}
    },
    {
        "name": "Trí Tuệ Cổ Thuật",
        "type": "passive",
        "desc": "[Nội tại] Mỗi khi gây sát thương bằng kỹ năng, hồi lại một lượng nhỏ Mana.",
        "required_class": ["Pháp sư"], "is_core_skill": True
    },
    {
        "name": "Dòng Chảy Bùng Nổ",
        "type": "passive",
        "desc": "[Nội tại] Sử dụng kỹ năng nguyên tố sẽ tạo ra Tích Nguyên Tố. Khi đạt 5 Tích, tự động thi triển 'Bùng Nổ Nguyên Tố'.",
        "required_class": ["Pháp sư"], "is_core_skill": True
    },
    {
        "name": "Bùng Nổ Nguyên Tố", "type": "magic", "power": 3.0, "element": "arcane",
        "desc": "Giải phóng toàn bộ năng lượng nguyên tố đã tích tụ, gây sát thương cực lớn và áp đặt hiệu ứng Choáng và Câm Lặng lên kẻ địch.",
        "learnable": False, # Không thể học, chỉ được kích hoạt
        "applies_effects": [{"name": "stun", "duration": 1}, {"name": "silence", "duration": 2}]
    },
    # --- Kỹ năng Nhà Nguyền Rủa ---
    {
        "name": "Nguyền Rủa Chảy Máu", "type": "debuff", "effect": "bleeding", "cooldown": 3, "cost": 15,
        "desc": "Gieo rắc lời nguyền đau đớn, khiến mục tiêu chảy máu từ từ.", "applies_effect": {"name": "bleeding", "duration": 3},
        "learnable": True, "required_class": ["Nhà Nguyền Rủa"], "is_core_skill": True,
        "level_up_bonuses": {
            3: [{"id": "bleed_inc_duration", "desc": "Tăng thời gian chảy máu thêm 1 lượt.", "type": "increase_duration", "value": 1}],
            5: [{"id": "bleed_add_slow", "desc": "Mục tiêu bị chảy máu cũng bị làm chậm.", "type": "add_effect", "effect": "slowed", "duration": 2}]
        }
    },
    {
        "name": "Bùng Nổ Nguyền Rủa", "type": "attack", "power": 1.0, "cooldown": 4, "cost": 30,
        "desc": "Kích nổ tất cả các hiệu ứng bất lợi trên mục tiêu để gây sát thương hắc ám.",
        "learnable": True, "required_class": ["Nhà Nguyền Rủa"], "is_core_skill": True,
        "level_up_bonuses": {
            3: [{"id": "detonate_inc_dmg", "desc": "Tăng 10% sát thương cho mỗi lời nguyền được kích nổ.", "type": "increase_power_per_debuff", "value": 0.1}],
            5: [{"id": "detonate_refund_mana", "desc": "Hoàn lại 20% mana đã tiêu tốn nếu kích nổ từ 3 lời nguyền trở lên.", "type": "refund_mana_on_multi_detonate", "value": 0.2}]
        },
        "consumes_debuffs": { # Cơ chế "tiêu thụ" đặc biệt
            "scaling_type": "damage_per_debuff",
            "bonus": 0.5, # Tăng 50% sát thương cho mỗi hiệu ứng bất lợi được kích nổ
            "secondary_effects": [ # Các hiệu ứng phụ khi kích nổ
                {"debuff_id": "bleeding", "effect_type": "instant_damage", "value": 0.2}, # Gây thêm 20% sát thương nếu debuff chính là chảy máu
                {"debuff_id": "decay", "effect_type": "healing_block", "duration": 2} # Chặn hồi máu nếu debuff chính là phân rã
            ]
        }
    },
    {
        "name": "Kích Nổ Suy Yếu", "type": "attack", "power": 0.5, "cooldown": 5, "cost": 35,
        "desc": "Kích nổ hiệu ứng 'Suy Yếu' trên mục tiêu, gây sát thương Hắc Ám dựa trên số cộng dồn.",
        "learnable": True, "required_class": ["Nhà Nguyền Rủa"], "is_core_skill": True,
        "element": "void",
        "level_up_bonuses": {
            3: [{"id": "detonate_weaken_inc_dmg", "desc": "Tăng 15% sát thương mỗi cộng dồn.", "type": "increase_damage_per_stack", "value": 0.15}],
            5: [{"id": "detonate_weaken_add_fear", "desc": "Có 50% cơ hội gây hiệu ứng Sợ Hãi trong 1 lượt.", "type": "add_fear_chance", "value": 0.5}]
        },
        "detonates_effect": {"name": "weakened", "damage_per_stack": 0.8} # Gây thêm 80% sát thương (dựa trên power) cho mỗi stack
    },
    # --- Kỹ năng Mục sư ---
    {
        "name": "Chữa Lành", "type": "heal", "power": 0.3, "cooldown": 2, "cost": 25, "action_type": "normal",
        "desc": "Hồi một lượng máu cho bản thân và tất cả linh thú dựa trên Sức mạnh Hồi phục.",
        "learnable": True, "required_class": ["Mục sư", "Thánh Sư", "Chiến Mục"], "is_core_skill": True,
        "level_up_bonuses": {
            3: [{"id": "heal_inc_power", "desc": "Tăng 20% lượng máu hồi phục.", "type": "increase_power", "value": 0.2}],
            5: [{"id": "heal_add_cleanse", "desc": "Có 30% cơ hội thanh tẩy 1 hiệu ứng xấu.", "type": "add_cleanse_chance", "value": 0.3}]
        },
        "generates": {"resource": "faith", "value": 15} # Hồi máu cũng tạo ra Niềm Tin
    },
    {
        "name": "Can Thiệp Thánh Thần", "type": "heal", "power": 0.8, "cooldown": 8, "cost": 50,
        "desc": "Tiêu thụ 50 Niềm Tin để tạo ra một vụ nổ hồi máu cực lớn và thanh tẩy 1 hiệu ứng xấu.",
        "learnable": True, "required_class": ["Mục sư"], "is_core_skill": True,
        "level_up_bonuses": {
            3: [{"id": "divine_inc_heal", "desc": "Tăng lượng máu hồi phục lên 90% HP tối đa.", "type": "increase_power", "value": 0.1}],
            5: [{"id": "divine_cleanse_all", "desc": "Thanh tẩy TOÀN BỘ hiệu ứng xấu.", "type": "cleanse_all_debuffs", "value": 1.0}]
        },
        "consumes": {"resource": "faith", "cost": 50}
    },
    {
        "name": "Thánh Quang Trừng Phạt", "type": "damage", "power": 1.4, "element": "holy",
        "desc": "Tấn công mục tiêu bằng ánh sáng thánh, gây sát thương dựa trên cả Attack và Healing Power.",
        "learnable": True, "required_class": ["Mục sư"]
    },
    {
        "name": "Thánh Quang Phán Xét", "type": "damage", "power": 1.0, "element": "holy", "cooldown": 3, "cost": 20,
        "desc": "Vừa tấn công kẻ địch, vừa hồi một lượng nhỏ máu cho bản thân.",
        "learnable": True, "required_class": ["Mục sư"], "is_core_skill": True,
        "level_up_bonuses": {
            3: [{"id": "judgment_inc_dmg", "desc": "Tăng 15% sát thương.", "type": "increase_power", "value": 0.15}],
            5: [{"id": "judgment_inc_heal", "desc": "Tăng lượng máu hồi phục cho bản thân lên 15% HP tối đa.", "type": "increase_self_heal", "value": 0.05}]
        }
    },
    # --- Kỹ năng chung (không phải core skill của class nào) ---
    {
        "name": "attack", "type": "attack", "power": 1.0,
        "desc": "Một đòn tấn công vật lý cơ bản."
        # Không learnable, là hành động mặc định
    },
    # 🩸 Tấn công vật lý
    {
        "name": "Tốc Chiến",
        "type": "damage",
        "power": 1.2,
        "desc": "Đánh nhanh gây thêm sát thương nhẹ.",
        "crit": 0.1,
        "learnable": True,
        "required_class": ["Chiến binh", "Sát thủ", "Cung Thủ", "Chiến Binh Cổ Ngữ"],
        "is_core_skill": True # Đánh dấu là kỹ năng cốt lõi
    },
    {
        "name": "Đâm Xuyên Phá",
        "type": "damage",
        "power": 1.1,
        "effect": "ignore_defense",
        "desc": "Đâm xuyên giáp, bỏ qua 30% phòng thủ đối phương.",
        "learnable": True,
        "required_class": ["Sát thủ", "Cung Thủ"]
    },
    {
        "name": "Liều Mạng",
        "type": "attack",
        "power": 1.6, "cost": 0, "cooldown": 3,
        "desc": "Một đòn tấn công liều lĩnh, gây sát thương lớn và tạo ra một lượng Nộ khổng lồ, nhưng khiến bản thân bị giảm 20% phòng thủ trong 1 lượt.",
        "learnable": True, "required_class": ["Chiến binh", "Chiến Binh Cổ Ngữ"], "is_core_skill": True,
        "generates": {"resource": "rage", "value": 40}, # Tạo ra một lượng Nộ lớn
        "applies_effect": {"name": "self_def_down", "duration": 2, "target": "self"} # Hiệu ứng tự áp dụng
    },
    {
        "name": "Phi Tiêu Độc", "type": "damage", "power": 1.1, "cost": 15,
        "desc": "Ném một phi tiêu tẩm độc, có khả năng gây hiệu ứng Trúng Độc.",
        "learnable": True, "required_class": ["Sát thủ"], "is_core_skill": True,
        "applies_effect": {"name": "poison", "duration": 3, "chance": 0.4} # 40% cơ hội gây độc
    },
    {
        "name": "Phản Đòn",
        "type": "counter", "cost": 10,
        "power": 0.5,
        "action_type": "quick", "cooldown": 4,
        "desc": "Phản lại 50% sát thương nhận trong lượt bị tấn công.",
        "learnable": True,
        "required_class": ["Chiến binh"]
    },

    # 🔥 Nguyên tố phép
    {
        "name": "Cầu Lửa",
        "type": "damage",
        "power": 1.4, "cost": 15,
        "element": "fire", "cooldown": 2,
        "effect": "burn", # Hiệu ứng cơ bản
        "desc": "Phóng cầu lửa gây sát thương phép và có 10% gây bỏng.",
        "learnable": True, "required_class": ["Pháp sư", "Nhà Nguyền Rủa"],
        "generates": {"resource": "elemental_stacks", "value": 1}, # SỬA LỖI: Thêm logic tạo Tích Nguyên Tố
        "interacts_with": "elemental_flow", # Báo hiệu kỹ năng này tương tác với Dòng Chảy Nguyên Tố
        "level_up_bonuses": { # Cấu trúc mới: mỗi cấp là một danh sách các lựa chọn
            3: [
                {"id": "fireball_burn_chance", "name": "Ngọn Lửa Dữ Dội", "desc": "+20% tỉ lệ gây bỏng.", "type": "increase_burn_chance", "value": 0.20},
                {"id": "fireball_direct_damage", "name": "Sức Nóng Bùng Nổ", "desc": "+15% sát thương trực tiếp.", "type": "increase_power", "value": 0.15}
            ],
            5: [
                {"id": "fireball_spread", "name": "Lửa Lan", "desc": "25% cơ hội hiệu ứng bỏng lan sang kẻ địch khác.", "type": "add_effect", "effect": "spread_burn", "value": 0.25},
                {"id": "fireball_armor_melt", "name": "Lửa Yếu Hóa", "desc": "Mục tiêu bị bỏng sẽ bị giảm 10% phòng thủ.", "type": "add_effect", "effect": "armor_melt_on_burn", "value": 0.1}
            ],
            7: [
                {"id": "fireball_mastery", "name": "Bậc Thầy Hỏa Cầu", "desc": "Giảm 50% kháng lửa của mục tiêu.", "type": "add_effect", "effect": "reduce_fire_resist", "value": 0.5},
                {"id": "fireball_explosion", "name": "Vụ Nổ Lớn", "desc": "Gây 25% sát thương lan ra các mục tiêu bên cạnh.", "type": "add_effect", "effect": "splash_damage", "value": 0.25}
            ]
        }
    },
    {
        "name": "Sấm Sét",
        "type": "damage",
        "power": 1.8,
        "element": "electric", "cooldown": 4, "cost": 20, "is_core_skill": True,
        "desc": "Gây sát thương điện cao nhưng tiêu tốn nhiều năng lượng.",
        "learnable": True
    },
    {
        "name": "Gió Lốc",
        "type": "damage",
        "power": 1.25, "cost": 20,
        "element": "wind", "cooldown": 3,
        "effect": "stun", "is_core_skill": True,
        "desc": "Tấn công nhẹ, 30% cơ hội làm choáng kẻ địch.",
        "learnable": True
    },
    {
        "name": "Băng Giá",
        "type": "damage",
        "power": 1.3, "cost": 15,
        "element": "ice", "cooldown": 2,
        "effect": "slow", "is_core_skill": True,
        "desc": "Tấn công làm chậm đối thủ, giảm tốc độ trong 2 lượt.",
        "learnable": True,
        "generates": {"resource": "elemental_stacks", "value": 1}, # SỬA LỖI: Thêm logic tạo Tích Nguyên Tố
        "interacts_with": "elemental_flow" # Báo hiệu kỹ năng này tương tác với Dòng Chảy Nguyên Tố
    },
    {
        "name": "Bão Băng", "cooldown": 5, "cost": 35,
        "type": "damage",
        "power": 1.1,
        "element": "frozen",
        "desc": "Tạo ra một cơn bão tuyết, gây sát thương và làm chậm tất cả kẻ địch.", "is_core_skill": True,
        "learnable": True, "required_class": ["Pháp sư"]
    },

    # 🧙 Buff / Hồi phục
    {
        "name": "Hồi Phục",
        "type": "heal", "cost": 30,
        "power": 0.25, "cooldown": 4,
        "desc": "Hồi lại 25% HP tối đa.",
        "learnable": True
    },
    {
        "name": "Khiên Ánh Sáng", "cost": 15,
        "type": "buff",
        "effect": "def_up", "cooldown": 4,
        "action_type": "quick", # Bổ sung để AI có thể dùng như hành động nhanh
        "duration": 2,
        "desc": "Tăng 30% phòng thủ trong 2 lượt.",
        "learnable": True,
        "required_class": ["Chiến binh", "Mục sư", "Chiến Binh Cổ Ngữ"], "is_core_skill": True,
        "level_up_bonuses": {
            3: [{"id": "shield_inc_def", "desc": "Tăng thêm 10% phòng thủ.", "type": "increase_power", "value": 0.1}],
            5: [{"id": "shield_add_reflect", "desc": "Phản lại 5% sát thương vật lý nhận vào.", "type": "add_reflect_damage", "value": 0.05}]
        }
    },
    {
        "name": "Tăng Cường",
        "type": "buff", "cost": 20,
        "effect": "atk_up", "cooldown": 5, "target": "self",
        "duration": 3,
        "desc": "Tăng 20% sát thương vật lý trong 3 lượt.",
        "learnable": True, "required_class": ["Chiến binh", "Sát thủ", "Cung Thủ"],
        "applies_effect": {"name": "atk_up", "duration": 3, "target": "self"}
    },
    {
        "name": "Tập Trung", "cost": 15,
        "effect": "crit_up", "cooldown": 5,
        "duration": 2, "is_core_skill": True,
        "desc": "Tăng tỉ lệ chí mạng 15% trong 2 lượt.",
        "learnable": True, "required_class": ["Sát thủ", "Cung Thủ"], "applies_effect": {"name": "crit_boost", "duration": 2}
    },
    {
        "name": "Hấp Thụ Sinh Lực", "type": "damage", "cost": 25,
        "power": 1.1, "cooldown": 3,
        "effect": "life_steal",
        "desc": "Gây sát thương phép và hồi lại 50% lượng sát thương gây ra.",
        "learnable": True, "is_core_skill": True,
        "level_up_bonuses": {
            3: [{"id": "lifesteal_inc_ratio", "desc": "Tăng tỉ lệ hút máu lên 60%.", "type": "increase_lifesteal_ratio", "value": 0.1}],
            5: [{"id": "lifesteal_add_dot", "desc": "Nếu mục tiêu bị kết liễu, hồi phục thêm 10% HP trong 2 lượt.", "type": "add_regen_on_kill", "value": 0.1}]
        },
        "required_class": ["Nhà Nguyền Rủa", "Sát thủ"]
    },

    # 💀 Kỹ năng đặc biệt / hiếm
    {
        "name": "Hủy Diệt Linh Hồn", "cost": 50,
        "type": "ultimate", "cooldown": 10,
        "effect": "hp_based",
        "desc": "Gây sát thương lớn dựa trên 50% HP còn lại của đối thủ."
    },
    {
        "name": "Hồi Sinh Linh Thú", "cooldown": 5, "cost": 60,
        "type": "revive_summon",
        "desc": "Hồi sinh một linh thú đồng hành đã bị hạ gục với 50% máu.", "is_core_skill": True,
        "learnable": True, "required_class": ["Triệu hồi sư", "Thánh Sư"], 
        "power": 0.5, # Hồi 50% máu
        "level_up_bonuses": {
            3: [{"id": "hoisinh_inc_hp", "desc": "Linh thú được hồi sinh với 70% máu.", "type": "increase_power", "value": 0.2}],
            5: [{"id": "hoisinh_add_buff", "desc": "Linh thú được hồi sinh nhận ngay hiệu ứng Tăng Cường trong 2 lượt.", "type": "add_effect", "effect": "atk_up", "duration": 2}]
        }
    },
    {
        "name": "Linh Thú Cường Hóa",
        "type": "buff",
        "desc": "Cường hóa vĩnh viễn một linh thú được chọn, tăng mạnh chỉ số của nó.",
        "learnable": True, "required_class": ["Triệu hồi sư"], "is_core_skill": True
    },
    {
        "name": "Triệu Hồi Golem", "cooldown": 8, "cost": 80,
        "type": "summon", "is_core_skill": True,
        "desc": "[Kỹ năng Đặc biệt] Triệu hồi một Golem Đá khổng lồ với khả năng phòng thủ vượt trội để chiến đấu cùng.",
        "learnable": False # Quan trọng: Không thể học, chỉ có từ trang bị
    },
    {
        "name": "Triệu Hồi Ảo Ảnh", "cooldown": 6, "cost": 50,
        "type": "summon",
        "desc": "Tạo ra một Ảo Ảnh từ cõi âm trong 3 lượt để thu hút hỏa lực của địch.",
        "learnable": True, "required_class": ["Kẻ Gọi Hồn"], "is_core_skill": True # Kỹ năng của lớp tiến hóa mới
    },
    {
        "name": "Cường Hóa Cổ Ngữ", "cooldown": 4, "cost": 10,
        "type": "buff", "action_type": "quick",
        "effect": "rune_charge", "is_core_skill": True, 
        "desc": "Tập trung cao độ, tăng nhanh tốc độ tích lũy Cổ Ngữ nhưng giảm phòng thủ."
    },
    {
        "name": "Nguyền Rủa Phân Rã", "type": "debuff", "cooldown": 4, "cost": 20,
        "applies_effect": {"name": "decay", "duration": 4},
        "effect": "decay",
        "desc": "Gây ra lời nguyền thối rữa, gây sát thương theo thời gian và giảm khả năng hồi máu của mục tiêu.", "is_core_skill": True,
        "learnable": True, "required_class": ["Nhà Nguyền Rủa"]
    },
    {
        "name": "Trừng Phạt Cao Cấp",
        "type": "damage",
        "power": 2.0, "cooldown": 6, "cost": 30, 
        "element": "holy",
        "desc": "Tiêu thụ Niềm Tin để gây sát thương phép cực lớn.",
        "consumes": {"resource": "faith", "cost": 50}
    },
    {
        "name": "Tư Thế Phòng Thủ", "type": "buff", "action_type": "quick", "cooldown": 5, "is_core_skill": True,
        "desc": "Vào thế thủ, tăng mạnh phòng thủ nhưng không thể né tránh.", "action_type": "quick",
        "level_up_bonuses": {
            3: [{"id": "defstance_inc_def", "desc": "Tăng thêm 20% phòng thủ.", "type": "increase_power", "value": 0.2}],
            5: [{"id": "defstance_add_taunt", "desc": "Khi vào thế thủ, tự động khiêu khích kẻ địch trong 1 lượt.", "type": "add_taunt_on_activate", "value": 1}]
        }
    },
    {
        "name": "Ẩn Thân", "type": "buff", "action_type": "quick", "cooldown": 5, "is_core_skill": True,
        "desc": "Hòa mình vào bóng tối, trở nên vô hình, tích lũy 1 Điểm Combo và chuẩn bị cho đòn đánh tiếp theo.", "action_type": "quick",
        "generates": {
            "resource": "combo_points",
            "value": 1
        },
        "level_up_bonuses": {
            3: [{"id": "stealth_reduce_cd", "desc": "Giảm 1 lượt hồi chiêu.", "type": "reduce_cooldown", "value": 1}],
            5: [{"id": "stealth_add_crit", "desc": "Đòn đánh đầu tiên sau khi tàng hình có thêm 25% tỉ lệ chí mạng.", "type": "add_crit_on_stealth_hit", "value": 0.25}]
        },
        # SỬA LỖI: Thêm logic áp dụng hiệu ứng tàng hình
        "applies_effect": {"name": "stealth", "duration": 2, "target": "self"} # Tàng hình trong 2 lượt
    },
    {
        "name": "Nhìn Thấu Điểm Yếu",
        "type": "passive",
        "desc": "[Nội tại] Mỗi đòn tấn công có 25% cơ hội nhìn thấu điểm yếu của địch, khiến kỹ năng tiếp theo chắc chắn chí mạng.",
        "required_class": ["Sát thủ"], "is_core_skill": True
    },
    {
        "name": "Bản Năng Sinh Tồn",
        "type": "passive",
        "effect": "auto_heal_low_hp",
        "desc": "Khi HP < 20% → hồi 30% HP một lần duy nhất."
    },
    {
        "name": "Hơi Thở Rồng",
        "type": "damage", "cost": 60,
        "power": 2.0, "cooldown": 7,
        "element": "chaos",
        "desc": "Thở ra luồng nguyên tố hỗn hợp, gây sát thương xuyên buff."
    },
    {
        "name": "Tái Sinh",
        "type": "passive",
        "effect": "revive_once",
        "desc": "10% cơ hội hồi sinh với 50% HP sau khi chết."
    },
    {
        "name": "Tụ Năng Lượng", "type": "buff", "action_type": "quick", "cost": 5,
        "desc": "Tụ năng lượng, cường hóa kỹ năng nguyên tố tiếp theo và tạo ra 1 Tích Nguyên Tố.", "action_type": "quick", "is_core_skill": True,
        "consumes": {"resource": "mana", "cost": 5}, # Chuyển cost vào consumes để tương thích
        "generates": {"resource": "elemental_stacks", "value": 1}
    },    
    {
        "name": "Tập Trung Ngắm Bắn", "type": "buff", "action_type": "quick", "cost": 5, "target": "self", "is_core_skill": True,
        "desc": "Chuẩn bị cho một phát bắn mạnh mẽ, nạp một Mũi Tên Đặc Biệt.", "action_type": "quick"
    },    
    {
        "name": "Lời Nguyền Suy Yếu", "type": "debuff", "action_type": "quick", "cost": 10,
        "desc": "Làm suy yếu phòng thủ của kẻ địch.", "applies_effect": {"name": "weakened", "duration": 3}, "is_core_skill": True,
        "level_up_bonuses": {
            3: [{"id": "weaken_inc_stacks", "desc": "Tăng giới hạn cộng dồn lên 4.", "type": "increase_max_stacks", "value": 1}],
            5: [{"id": "weaken_add_vuln", "desc": "Mục tiêu bị Suy Yếu cũng nhận thêm 5% sát thương phép.", "type": "add_magic_vuln", "value": 0.05}]
        }
    },
    {
        "name": "Cổ Ngữ Hấp Thụ", "type": "buff", "action_type": "quick", "cooldown": 3, "target": "self",
        "desc": "Tiêu thụ Cổ Ngữ để tạo ra một tấm khiên phòng thủ.",
        "consumes": {"resource": "rune_points", "scaling_type": "shield", "per_point_bonus": 20}, "is_core_skill": True
    },
    {
        "name": "Linh Thú Cuồng Nộ", "type": "buff", "action_type": "quick", "cooldown": 5, "cost": 30,
        "desc": "Truyền Cuồng Nộ để tăng sức mạnh cho toàn bộ linh thú.", "is_core_skill": True,
        "level_up_bonuses": {
            3: [{"id": "cuongno_inc_power", "desc": "Tăng thêm 15% sức tấn công cho linh thú.", "type": "increase_power", "value": 0.15}],
            5: [{"id": "cuongno_add_def", "desc": "Linh thú cũng được tăng 20% phòng thủ.", "type": "add_effect", "effect": "def_up", "duration": 3}]
        }
    },    
    { 
        "name": "Liên Kết Sự Sống", "type": "heal", "cooldown": 3, "cost": 25,
        "desc": "Hồi máu cho tất cả linh thú dựa trên Sức mạnh Triệu hồi.", "is_core_skill": True,
        "level_up_bonuses": {
            3: [{"id": "lienket_inc_heal", "desc": "Tăng 25% lượng máu hồi phục.", "type": "increase_power", "value": 0.25}],
            5: [{"id": "lienket_add_regen", "desc": "Linh thú được hồi máu theo thời gian trong 2 lượt.", "type": "add_effect", "effect": "regen", "duration": 2}]
        }
    },
    {
        "name": "Chỉ Huy Linh Thú", "type": "command",
        "action_type": "quick", "cooldown": 3, "cost": 20,
        "desc": "Ra lệnh cho tất cả linh thú tấn công mục tiêu ngay lập tức.", "is_core_skill": True,
        "level_up_bonuses": {
            3: [{"id": "chihuy_reduce_cd", "desc": "Giảm 1 lượt hồi chiêu.", "type": "reduce_cooldown", "value": 1}],
            5: [{"id": "chihuy_add_crit", "desc": "Đòn tấn công của linh thú có thêm 20% tỉ lệ chí mạng.", "type": "add_effect", "effect": "crit_boost", "duration": 1}]
        }
    },
    { "name": "Dịch Chuyển Sát Na", "type": "buff", "action_type": "quick", "desc": "Trở nên gần như không thể bị tấn công trong giây lát.", "cooldown": 6, "cost": 35, "is_core_skill": True },
    {
        "name": "Tia Năng Lượng Hắc Ám", "type": "magic", "power": 1.2, "element": "void", "cost": 10,
        "desc": "Bắn một tia năng lượng hắc ám, gây sát thương phép cơ bản. Có 25% cơ hội ngẫu nhiên áp dụng một lời nguyền.",
        "learnable": True, "required_class": ["Nhà Nguyền Rủa"], "is_core_skill": True,
        "random_debuff": {"chance": 0.25, "pool": ["bleeding", "decay", "weakened"]}
    },
    {"name": "Mũi Tên Gió", "type": "damage", "power": 1.5, "effect": "slow", "desc": "Gây sát thương và làm chậm đối thủ, giảm tốc độ trong 2 lượt.", "learnable": True, "required_class": ["Cung Thủ"], "cost": 20, "applies_effect": {"name": "slowed", "duration": 2}, "is_core_skill": True},
    # --- Kỹ năng Huyết Thống Mới ---
    {
        "name": "Ám Ảnh Hư Không", "type": "damage", "power": 0.8, "element": "void", "effect": "shadow_curse",
        "desc": "[Huyết Thống] Gây sát thương hắc ám và nguyền rủa kẻ địch, khiến chúng mất máu từ từ.", "is_bloodline_skill": True, "applies_effect": {"name": "shadow_curse", "duration": 3},
        "learnable": True
    },
    {
        "name": "Lôi Thần Kích", "type": "magic", "power": 1.7, "element": "electric", "effect": "paralyze",
        "desc": "[Huyết Thống] Một đòn sấm sét mạnh mẽ có khả năng làm tê liệt hoàn toàn kẻ địch.", "is_bloodline_skill": True,
        "learnable": True
    },
    {
        "name": "Hồi Sinh Vĩnh Cửu", "type": "passive", "effect": "revive_unlimited",
        "desc": "[Huyết Thống] Khi bị hạ gục, có 30% cơ hội hồi sinh với 40% máu.", "is_bloodline_skill": True,
        "learnable": True
    },
    {
        "name": "Máu Thù Hận", "type": "passive", "effect": "damage_reflection",
        "desc": "[Huyết Thống] Phản lại 15% sát thương vật lý nhận vào cho kẻ tấn công.", "is_bloodline_skill": True,
        "learnable": True
    },
    {
        "name": "Dòng Chảy Bí Ẩn", "type": "passive", "effect": "arcane_explosion",
        "desc": "[Huyết Thống] Các đòn tấn công phép có 20% cơ hội gây ra một vụ nổ năng lượng nhỏ, gây thêm sát thương.", "is_bloodline_skill": True,
        "learnable": True
    },
    {
        "name": "Mắt Ưng Huyết Lệ", "type": "passive", "effect": "blood_mark",
        "desc": "[Huyết Thống] Các đòn tấn công có 15% cơ hội đánh dấu 'Huyết Lệ' lên kẻ địch, khiến chúng nhận thêm 10% sát thương trong 3 lượt.", "is_bloodline_skill": True,
        "learnable": True, "applies_effect": {"name": "blood_mark", "duration": 3, "target": "target"}
    },
    {
        "name": "Giao Ước Bất Diệt", "type": "passive", "effect": "summon_revive",
        "desc": "[Huyết Thống] Linh thú bị hạ gục có 25% cơ hội được hồi sinh ngay lập tức với 30% máu.", "is_bloodline_skill": True,
        "learnable": True
    },
    {
        "name": "Cổ Ngữ Huyết Thệ", "type": "passive", "effect": "runic_detonation",
        "desc": "[Huyết Thống] Khi giải phóng Cổ Ngữ, gây thêm một vụ nổ nhỏ dựa trên số điểm đã tiêu thụ.", "is_bloodline_skill": True,
        "learnable": True
    },
    {
        "name": "Bào tử chảy máu", "type": "debuff", "effect": "bleeding", "cooldown": 3, "cost": 10,
        "desc": "Phóng ra các bào tử, khiến mục tiêu chảy máu từ từ. Có thể học được dưới dạng kỹ năng Huyết Thống.",
        "is_bloodline_skill": True,
        "learnable": True,
        "applies_effect": {"name": "bleeding", "duration": 3}
    },
    {
        "name": "Chạm Ăn Mòn", "type": "debuff", "effect": "armor_shred", "cooldown": 4, "cost": 0,
        "desc": "Một cú chạm làm tan chảy giáp của đối phương.",
        "learnable": False, "required_class": ["Monster"],
        "applies_effect": {"name": "armor_shred", "duration": 3}
    },
    # --- Kỹ năng gốc của quái vật (để đăng ký handler) ---
    {
        "name": "Hút Linh Hồn", "type": "debuff", "applies_effect": {"name": "weakened", "duration": 2}
    },
    {
        "name": "Xé Thời Gian", "type": "debuff", "applies_effect": {"name": "stun", "duration": 1}
    },
    {
        "name": "Bạo Kích Linh Hồn", "type": "damage", "power": 1.5
    },
    { "name": "Thì Thầm Đêm", "type": "debuff", "applies_effect": {"name": "fear", "duration": 2} }
]

# --- Hệ thống Combo Kỹ năng ---
# Cấu trúc mới: Danh sách các định nghĩa combo
SKILL_COMBOS = [
 # Existing Combos
 {
    'name': "Sốc Nhiệt", 
    'combo_from': ['Cầu Lửa', 'Băng Giá'], 
    'description': "Kết hợp Lửa và Băng gây ra một vụ nổ năng lượng, gây sát thương và chắc chắn làm choáng kẻ địch.", 
    'effect': 'thermal_shock', 
    'params': {'damage_multiplier': 1.5, 'stun_chance': 1.0}, # Sát thương vừa phải nhưng chắc chắn gây choáng
    'type': 'combo'
 },
 {'name': "Mũi Tiêm Chết Người", 'combo_from': ['Ẩn Thân', 'Phi Tiêu Độc'], 'description': "Tẩm độc vào phi tiêu từ trong bóng tối, khiến độc tố phát tác một phần ngay lập tức và mạnh hơn.", 'effect': 'lethal_injection', 'params': {'instant_dot_damage_multiplier': 0.5, 'duration_increase': 2}, 'type': 'combo'},
 {'name': "Pháo Đài Phản Kích", 'combo_from': ['Tư Thế Phòng Thủ', 'Khiên Phản Công'], 'description': "Chuyển từ thế thủ vững chắc sang phản công ngay lập tức, tăng sát thương phản đòn và gây choáng.", 'effect': 'fortress_counter', 'params': {'counter_damage_multiplier': 1.5, 'stun_chance': 0.5}, 'type': 'combo'},
    # NEW COMBO SKILLS
 {"name": "Liên Kích Bóng Tối", "combo_from": ["Tốc Chiến", "Liều Mạng"], "effect": "blind", "description": "Khi dùng sau 'Tốc Chiến' hoặc 'Liều Mạng', tung đòn bóng tối khiến đối thủ mù trong 1 lượt.", 'type': 'combo'},
 {"name": "Phá Kết Giới", "combo_from": ["Cầu Lửa", "Sấm Sét"], "effect": "def_break", "description": "Dùng ngay sau phép nguyên tố gây nổ ma lực, giảm mạnh phòng thủ phép của đối thủ.", 'type': 'combo'},
 {"name": "Chuỗi Kích Tử Thần", "combo_from": ["Phản Đòn", "Tốc Chiến"], "effect": "crit_damage_stun", "description": "Sử dụng 'Tốc Chiến' ngay sau khi 'Phản Đòn' thành công sẽ tung ra một đòn phản công chí mạng, có khả năng gây choáng.", 'type': 'combo'},
    {"name": "Vụ Nổ Nguyên Tố", "combo_from": ["Băng Giá", "Cầu Lửa"], "effect": "stun_aoe", "description": "Kết hợp băng và lửa tạo vụ nổ làm choáng toàn bộ kẻ địch.", 'type': 'combo'},
    {"name": "Thánh Quang Phản Kích", "combo_from": ["Khiên Ánh Sáng", "Hấp Thụ Sinh Lực"], "effect": "holy_burst", "description": "Sau khi bật Khiên Ánh Sáng, dùng năng lượng sinh lực để phản công toàn diện.", 'type': 'combo'},
    {"name": "Giam Cầm Linh Hồn", "combo_from": ["Nguyền Rủa Phân Rã", "Bùng Nổ Nguyền Rủa"], "effect": "soul_imprisonment", "description": "Kích nổ lời nguyền Phân Rã, chặn hoàn toàn khả năng hồi máu của mục tiêu.", 'type': 'combo', 'params': {'duration': 3}},
    {"name": "Cổ Ngữ Quá Tải", "combo_from": ["Cường Hóa Cổ Ngữ", "Giải Phóng Cổ Ngữ"], "effect": "runic_overload", "description": "Giải phóng Cổ Ngữ khi đang được Cường Hóa, tạo ra một vụ nổ năng lượng lan.", 'type': 'combo', 'params': {'splash_multiplier': 0.5}},
    {"name": "Mưa Tên Hủy Diệt", "combo_from": ["Mũi Tên Đánh Dấu", "Tên Xuyên Phá"], "effect": "annihilating_arrow_rain", "description": "Sau khi đánh dấu, phát bắn tiếp theo trở nên cực kỳ mạnh mẽ, gây sát thương chí mạng và bỏ qua một phần giáp.", 'type': 'combo'},
    {"name": "Hiến Tế Tối Thượng", "combo_from": ["Linh Thú Cuồng Nộ", "Hiến Tế Sức Mạnh"], "effect": "ultimate_sacrifice", "description": "Hiến tế một linh thú đang Cuồng Nộ để cường hóa cực mạnh các linh thú còn lại.", 'type': 'combo', 'params': {'atk_multiplier': 1.75, 'shield_ratio': 0.3}},
    {"name": "Phán Quyết Thiêng Liêng", "combo_from": ["Thánh Quang Trừng Phạt", "Thánh Quang Phán Xét"], "effect": "sacred_judgment", "description": "Tăng cường hiệu quả hồi máu của Phán Xét và có khả năng Nguyền Rủa kẻ địch.", 'type': 'combo', 'params': {'heal_multiplier': 1.5, 'curse_chance': 0.5}}
]

# Cập nhật lại SKILLS_DICT một lần duy nhất sau khi đã thêm tất cả các loại kỹ năng
SKILLS_DICT = {skill['name']: skill for skill in SKILLS}
