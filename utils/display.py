import sys, time

# Màu sắc hiển thị
RESET = '\033[0m'
BOLD = '\033[1m'
DIM = '\033[2m'
ITALIC = '\033[3m'
BRIGHT_RED = '\033[91m'
BRIGHT_GREEN = '\033[92m'
BRIGHT_YELLOW = '\033[93m'
BRIGHT_BLUE = '\033[94m'
BRIGHT_MAGENTA = '\033[95m'
BRIGHT_CYAN = '\033[96m'

def slow_print(text, delay=0.02, sep=''):
    """In từng ký tự, tạo hiệu ứng chậm"""
    for ch in text:
        sys.stdout.write(ch)
        sys.stdout.flush()
        time.sleep(delay)
    sys.stdout.write(sep+'\n')

def sep_line(char='-', title='', length=60):
    """In một dòng kẻ phân cách, có thể có tiêu đề ở giữa."""
    if not title:
        print(DIM + char * length + RESET)
    else:
        # Đảm bảo tiêu đề không có khoảng trắng thừa ở đầu và cuối
        title = title.strip()
        title_len = len(title)
        if title_len + 4 > length: # +4 cho khoảng trắng và các ký tự khác
            print(DIM + title + RESET)
        else:
            padding = length - title_len - 2 # -2 cho khoảng trắng quanh title
            left_padding = padding // 2
            right_padding = padding - left_padding
            print(DIM + (char * left_padding) + f" {title} " + (char * right_padding) + RESET)

def display_player_info(player):
    """Hiển thị thông tin chi tiết của người chơi, bao gồm cả kỹ năng và nâng cấp."""
    from player.classes import get_xp_for_level
    from data.skills import SKILLS_DICT

    sep_line("═", f" Thông tin nhân vật: {player['name']} ")
    print(f"  Lớp: {BRIGHT_YELLOW}{player['class']}{RESET} - Cấp: {BRIGHT_YELLOW}{player['level']}{RESET}")
    print(f"  Kinh nghiệm: {BRIGHT_CYAN}{player['exp']}/{get_xp_for_level(player['level'])}{RESET}")
    print(f"  Máu: {BRIGHT_GREEN}{player['hp']}/{player['max_hp']}{RESET}")
    print(f"  Mana: {BRIGHT_BLUE}{player.get('mana', 0)}/{player.get('max_mana', 0)}{RESET}")
    print(f"  Vàng: {BRIGHT_YELLOW}{player['gold']}{RESET} - Tinh chất: {BRIGHT_MAGENTA}{player['essence']}{RESET}")

    # Định nghĩa các chỉ số và cách hiển thị
    # (Lý tưởng nhất, cấu trúc này nên được định nghĩa ở một nơi tập trung hơn)
    STATS_DISPLAY_CONFIG = {
        'attack': {'name': 'Sát thương', 'format': '{:.1f}'},
        'defense': {'name': 'Phòng thủ', 'format': '{:.1f}'},
        'crit': {'name': 'Tỉ lệ chí mạng', 'format': '{:.1%}'},
        'evasion': {'name': 'Né tránh', 'format': '{:.1%}'},
        'block_chance': {'name': 'Tỉ lệ chặn', 'format': '{:.1%}'},
        'crit_damage': {'name': 'Sát thương chí mạng', 'format': 'x{:.2f}'},
        'magic_amplification': {'name': 'Khuếch đại phép', 'format': 'x{:.2f}'},
        'armor_penetration': {'name': 'Xuyên giáp', 'format': '{:.1%}'},
        'healing_power': {'name': 'Sức mạnh hồi phục', 'format': '{:.1f}'},
        'summoning_power': {'name': 'Sức mạnh triệu hồi', 'format': '{:.1f}'},
        'debuff_potency': {'name': 'Hiệu quả nguyền rủa', 'format': 'x{:.2f}'},
        'rune_charge_speed': {'name': 'Tốc độ tích Cổ Ngữ', 'format': 'x{:.2f}'},
        # Chỉ số độc nhất
        'rage_power': {'name': 'Sức mạnh Nộ', 'format': 'x{:.2f}'},
        'arcane_mastery': {'name': 'Bậc thầy Bí ẩn', 'format': 'x{:.2f}'},
        'shadow_affinity': {'name': 'Thân thuộc Bóng tối', 'format': 'x{:.2f}'},
        'precision': {'name': 'Độ chính xác', 'format': 'x{:.2f}'},
        'divinity': {'name': 'Thần tính', 'format': 'x{:.2f}'},
        'pact_strength': {'name': 'Sức mạnh Giao ước', 'format': 'x{:.2f}'},
        'curse_intensity': {'name': 'Cường độ Nguyền rủa', 'format': 'x{:.2f}'},
        'rune_attunement': {'name': 'Đồng điệu Cổ ngữ', 'format': 'x{:.2f}'},
    }

    # Hiển thị chỉ số
    stats_line = []
    for stat_key, config in STATS_DISPLAY_CONFIG.items():
        # Hiển thị chỉ số nếu nó tồn tại và không phải là giá trị mặc định (0 hoặc 1.0 cho các hệ số)
        default_value = 1.0 if 'x' in config['format'] else 0
        if player.get(stat_key, default_value) != default_value:
            value_str = config['format'].format(player[stat_key])
            stats_line.append(f"{config['name']}: {value_str}")
    print(f"  Chỉ số: {', '.join(stats_line)}")

    # Hiển thị kỹ năng
    print("\n--- Kỹ năng ---")
    for skill in player['skills']:
        skill_name = skill['name']
        skill_level = skill['level']
        skill_xp = skill['xp']
        xp_needed = skill_level * 5 # Giả sử 5 xp mỗi cấp
        
        skill_data = SKILLS_DICT.get(skill_name, {})
        desc = skill_data.get('desc', 'Không có mô tả.')
        
        print(f"\n  {BRIGHT_YELLOW}{skill_name}{RESET} (Cấp {skill_level}) - EXP: {skill_xp}/{xp_needed}")
        print(f"    └─ {ITALIC}{desc}{RESET}")

        # Hiển thị nâng cấp cột mốc tiếp theo
        bonuses = skill_data.get('level_up_bonuses', {})
        next_milestone = min([lvl for lvl in bonuses.keys() if lvl > skill_level], default=None)
        if next_milestone:
            print(f"    {BRIGHT_CYAN}  Cột mốc tiếp theo (Cấp {next_milestone}):{RESET}")
            for option in bonuses[next_milestone]:
                print(f"    {BRIGHT_CYAN}    - {option.get('desc', 'Nâng cấp không xác định')}{RESET}")

def display_item_info(item):
    """Hiển thị thông tin chi tiết của một vật phẩm."""
    if not item:
        return

    rarity_colors = {'common': '', 'uncommon': BRIGHT_GREEN, 'rare': BRIGHT_BLUE, 'epic': BRIGHT_MAGENTA, 'legendary': BRIGHT_YELLOW}
    rarity = item.get('rarity', 'common')
    color = rarity_colors.get(rarity, '')

    print(f"  {color}{item['name']}{RESET} ({rarity})")
    if item.get('slot'):
        print(f"    Slot: {item['slot'].title()}")

    stats_to_display = ['hp', 'mana', 'attack', 'defense', 'crit', 'crit_damage', 'evasion', 'block_chance', 'armor_penetration', 'magic_amplification', 'healing_power', 'summoning_power']
    stat_texts = []
    for stat in stats_to_display:
        if item.get(stat, 0) > 0:
            stat_texts.append(f"{stat.replace('_', ' ').title()}: +{item[stat]}")
    if stat_texts:
        print(f"    Chỉ số: {', '.join(stat_texts)}")
    if item.get('set'):
        print(f"    Bộ: {item['set']}")
