# d:\testSomething\data\sets.py

# Cấu trúc dữ liệu cho các bộ trang bị (Set Bonuses).
# Logic tính toán điểm thưởng từ các bộ này được xử lý trong hàm calculate_item_score
# tại module player.item_utils để tránh phụ thuộc vòng tròn.

SET_BONUSES = {
    'Cuồng Phong': {
        2: {'description': "+10% Tỉ lệ chí mạng", 'stats': {'crit': 0.10}},
        4: {'description': "+25% Sát thương chí mạng", 'stats': {'crit_damage': 0.25}},
        5: {'description': "+10% Né tránh, đòn đánh có 10% cơ hội làm chậm kẻ địch (1 lượt)", 'stats': {'evasion': 0.10}},
    },
    'Hộ Vệ Thép': {
        2: {'description': "+15% Phòng thủ", 'stats': {'defense': 0.15}},
        3: {'description': "Tăng 5% cơ hội đỡ đòn", 'stats': {'block_chance': 0.05}},
        4: {'description': "Khi bị tấn công, có 10% cơ hội hồi 5% HP tối đa", 'stats': {}}, # Cần logic đặc biệt
    },
    'Linh Thú': { # Bộ mới cho Triệu hồi sư
        2: {'description': "+15% Sức mạnh Triệu hồi", 'stats': {'summoning_power': 0.15}},
        3: {'description': "Linh thú gây thêm 10% sát thương", 'stats': {}}, # Cần logic đặc biệt
    },
    'Hắc Ám': { # Bộ mới cho Nhà Nguyền Rủa
        2: {'description': "+15% Hiệu quả Nguyền rủa", 'stats': {'debuff_potency': 0.15}},
        3: {'description': "Các lời nguyền có 15% cơ hội lan sang mục tiêu khác", 'stats': {}}, # Cần logic đặc biệt
    },
    'Cổ Ngữ': { # Bộ mới cho Chiến Binh Cổ Ngữ
        2: {'description': "+15% Tốc độ tích lũy Cổ Ngữ", 'stats': {'rune_charge_speed': 0.15}},
        3: {'description': "Khi giải phóng Cổ Ngữ, có 20% cơ hội gây choáng (1 lượt)", 'stats': {}}, # Cần logic đặc biệt
    },
    'Thánh Thần': { # Bộ mới cho Mục sư
        2: {'description': "+15% Sức mạnh Hồi phục", 'stats': {'healing_power': 0.15}},
        3: {'description': "Các kỹ năng hồi máu có 10% cơ hội thanh tẩy một hiệu ứng xấu", 'stats': {}},
    }, # Cần logic đặc biệt
    'Bóng Đêm': { # Bộ mới cho Sát thủ
        2: {'description': "+10% Né tránh, +5% Tỉ lệ chí mạng", 'stats': {'evasion': 0.10, 'crit': 0.05}},
        3: {'description': "Tấn công từ tàng hình gây thêm 20% sát thương", 'stats': {}}, # Cần logic đặc biệt
        4: {'description': "Sau khi tấn công từ tàng hình, có 25% cơ hội tái tàng hình", 'stats': {}}, # Cần logic đặc biệt
    },
    'Cổ Ngữ Sấm Sét': { # Bộ mới cho Chiến Binh Cổ Ngữ

        2: {'description': "+10% Tốc độ tích lũy Cổ Ngữ", 'stats': {'rune_charge_speed': 0.10}},
        3: {'description': "Khi giải phóng Cổ Ngữ, có 20% cơ hội gây choáng (1 lượt)", 'stats': {}}, # Cần logic đặc biệt
    }
}