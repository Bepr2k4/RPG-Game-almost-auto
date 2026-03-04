# d:\testSomething\data\skill_evolutions.py

"""
Hệ thống Tiến hóa Kỹ năng.
Đây là nguồn dữ liệu duy nhất cho việc tiến hóa kỹ năng.

Cấu trúc:
'Tên Kỹ Năng Gốc': {
    'level_req': Cấp độ yêu cầu để mở khóa thử thách tiến hóa.
    'challenge': Một hàm lambda kiểm tra điều kiện tiến hóa (ví dụ: tổng sát thương gây ra).
    'ai_goal': Gợi ý cho AI về cách hoàn thành thử thách.
    'evolutions': Một từ điển chứa các nhánh tiến hóa có thể chọn.
        'Tên Nhánh Tiến Hóa': {
            'description': 'Mô tả về nhánh tiến hóa này.',
            'mods': {
                'name': 'Tên Kỹ Năng Mới',
                'desc': 'Mô tả mới cho kỹ năng',
                # Các thay đổi khác cho chỉ số của kỹ năng
            }
        },
    'evolution_choice': { # Cấu trúc cũ hơn, có thể được tích hợp vào 'evolutions'
        'name': 'Tên kỹ năng mới',
        'description': 'Mô tả tiến hóa',
    },
}
"""

SKILL_EVOLUTIONS = {
    'Cầu Lửa': {
        'level_req': 5,
        'challenge': lambda p: p.get('stats_snapshot', {}).get('enemies_burned', 0) > 30,
        'ai_goal': {'type': 'stat_threshold', 'stat': 'enemies_burned', 'target': 30, 'action': 'Cầu Lửa', 'desc': 'gieo rắc ngọn lửa để làm chủ nguyên tố.'},
        'evolutions': {
            'Đại Hỏa Cầu': {
                'description': "Tăng mạnh sát thương và diện tích ảnh hưởng, nhưng tốn nhiều mana hơn.",
                'mods': {
                    'name': 'Đại Hỏa Cầu',
                    'desc': 'Tạo ra một quả cầu lửa khổng lồ gây sát thương cực lớn lên mục tiêu.',
                    'power_bonus': 0.8,
                    'cost_increase': 15,
                }
            },
            'Cầu Lửa Bám Dính': {
                'description': "Sát thương ban đầu thấp hơn nhưng chắc chắn gây hiệu ứng Bỏng trong thời gian dài.",
                'mods': {
                    'name': 'Cầu Lửa Bám Dính',
                    'desc': 'Ném một quả cầu lửa bám vào kẻ địch, gây sát thương và hiệu ứng bỏng kéo dài.',
                    'power_bonus': -0.2, # Giảm power để cân bằng
                    'add_effect': {'name': 'burn', 'duration': 5, 'chance': 1.0}
                }
            }
        }
    },
    'Khiên Kích': {
        'level_req': 5,
        'challenge': lambda p: p.get('stats_snapshot', {}).get('total_damage_blocked', 0) > 500,
        'ai_goal': {'type': 'stat_threshold', 'stat': 'total_damage_blocked', 'target': 500, 'action': 'Tư Thế Phòng Thủ', 'desc': 'tập trung phòng thủ để hoàn thiện kỹ năng Khiên.'},
        'evolutions': {
            'Khiên Kích Xung Chấn': {
                'description': "Tăng sát thương và có khả năng cao làm choáng kẻ địch.",
                'mods': {
                    'name': 'Khiên Kích Xung Chấn',
                    'desc': 'Dùng khiên tấn công mạnh, có khả năng gây choáng.',
                    'power_bonus': 0.3,
                    'add_effect': {'name': 'stun', 'duration': 1, 'chance': 0.4}
                }
            },
            'Khiên Kích Phá Giáp': {
                'description': "Sát thương không đổi nhưng làm giảm mạnh giáp của mục tiêu.",
                'mods': {
                    'name': 'Khiên Kích Phá Giáp',
                    'desc': 'Tấn công bằng khiên, làm giảm phòng thủ của kẻ địch.',
                    'add_effect': {'name': 'armor_break', 'duration': 3, 'magnitude': 0.3}
                }
            }
        }
    },
    'Ẩn Thân': {
        'level_req': 5,
        'challenge': lambda p: p.get('stats_snapshot', {}).get('successful_stealth_attacks', 0) > 20,
        'ai_goal': {'type': 'stat_threshold', 'stat': 'successful_stealth_attacks', 'target': 20, 'action': 'Ẩn Thân', 'desc': 'tận dụng bóng tối để mài giũa kỹ năng ám sát.'},
        'evolutions': {
            'Bóng Ma Hút Máu': {
                'description': "Đòn tấn công đầu tiên từ trạng thái tàng hình sẽ hút 50% sát thương gây ra.",
                'mods': { 'name': 'Bóng Ma Hút Máu', 'desc': "Đòn tấn công đầu tiên từ trạng thái tàng hình sẽ hút 50% sát thương gây ra.", 'add_effect': {'name': 'lifesteal_on_stealth_hit', 'value': 0.5} }
            }
        }
    },
    'Chữa Lành': {
        'level_req': 5,
        'challenge': lambda p: p.get('stats_snapshot', {}).get('total_healing_done', 0) > 2000,
        'ai_goal': {'type': 'stat_threshold', 'stat': 'total_healing_done', 'target': 2000, 'action': 'Chữa Lành', 'desc': 'tập trung chữa trị để đạt đến đỉnh cao của ánh sáng.'},
        'evolutions': {
            'Thánh Phạt Hồi Sinh': {
                'description': "Hồi máu đồng thời gây sát thương phép lên kẻ địch dựa trên sức mạnh hồi phục.",
                'mods': { 'name': 'Thánh Phạt Hồi Sinh', 'desc': "Hồi máu đồng thời gây sát thương phép lên kẻ địch dựa trên sức mạnh hồi phục.", 'add_effect': {'name': 'damage_on_heal', 'ratio': 0.7} }
            }
        }
    },
    'Thánh Quang Phán Xét': {
        'level_req': 5,
        'challenge': lambda p: p.get('stats_snapshot', {}).get('faith_spent', 0) > 500,
        'ai_goal': {'type': 'stat_threshold', 'stat': 'faith_spent', 'target': 500, 'action': 'Thánh Quang Phán Xét', 'desc': 'sử dụng Niềm Tin để mở khóa sức mạnh tối thượng.'},
        'evolutions': {
            'Trừng Phạt Cao Cấp': {
                'description': "Tiêu thụ Niềm Tin để gây sát thương phép cực lớn.",
                'mods': { 'name': 'Trừng Phạt Cao Cấp', 'desc': "Tiêu thụ Niềm Tin để gây sát thương phép cực lớn.", 'power_bonus': 1.0, 'consumes': {'resource': 'faith', 'cost': 50} }
            }
        }
    },
    'Khiên Ánh Sáng': {
        'level_req': 5,
        'challenge': lambda p: p.get('stats_snapshot', {}).get('times_shielded', 0) > 50,
        'ai_goal': {'type': 'stat_threshold', 'stat': 'times_shielded', 'target': 50, 'action': 'Khiên Ánh Sáng', 'desc': 'liên tục dựng khiên để tìm kiếm sự hoàn hảo trong phòng ngự.'},
        'evolutions': {
            'Thánh Khiên Toàn Năng': {
                'description': "Tăng mạnh phòng thủ và hồi 10% HP mỗi lượt.",
                'mods': { 'name': 'Thánh Khiên Toàn Năng', 'desc': "Tăng mạnh phòng thủ và hồi 10% HP mỗi lượt.", 'add_effect': {'name': 'regen', 'dot_value': -0.1, 'duration': 99} }
            }
        }
    }
}