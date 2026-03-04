# d:\testSomething\data\regions.py
ARENA_REGIONS = {
    'Hang Cổ': {
        'name': 'Hang Cổ',
        'description': 'Một hang động ẩm ướt, đầy nấm và các cỗ máy rỉ sét.',
        'monster_types_bias': ['Fungal', 'Mechanical'], # Ưu tiên các hệ này
        'environment_mods': {'fire': 0.85, 'water': 1.15, 'fungal': 1.1}, # Lửa yếu, Nước/Nấm mạnh
        'difficulty_mod': 1.0,
    },
    'Đảo Mộng': {
        'name': 'Đảo Mộng',
        'description': 'Hòn đảo nơi thực tại bị bóp méo, đầy những sinh vật từ hư không.',
        'monster_types_bias': ['Void', 'Eldritch'],
        'environment_mods': {'arcane': 1.2, 'physical': 0.9, 'holy': 0.9}, # Phép thuật mạnh, Vật lý/Thánh yếu
        'difficulty_mod': 1.1,
    },
    'Cổng Trí Tuệ': {
        'name': 'Cổng Trí Tuệ',
        'description': 'Một công trình cổ xưa phát ra năng lượng kỳ lạ, thu hút các thực thể điện và băng giá.',
        'monster_types_bias': ['Electric', 'Frozen', 'Necrotic'],
        'environment_mods': {'electric': 1.2, 'frozen': 1.2, 'necrotic': 0.85}, # Điện/Băng mạnh, Hoại tử yếu
        'difficulty_mod': 1.2,
    }
}