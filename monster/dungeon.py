# d:\testSomething\events\dungeon.py

import random
from utils.display import slow_print, sep_line, BRIGHT_RED, BRIGHT_YELLOW, BRIGHT_MAGENTA, RESET
from monster.generation import generate_monster, generate_hero_hunter
from combat.battle import battle
from loot.system import get_random_loot

def start_dungeon_event(player, region, loot_callback):
    """
    Bắt đầu sự kiện Hầm ngục Hỗn Loạn, bao gồm 5 đợt quái vật liên tiếp.
    """
    sep_line("!", "SỰ KIỆN: HẦM NGỤC HỖN LOẠN")
    slow_print(f"{BRIGHT_RED}Mặt đất dưới chân {player['name']} rung chuyển và sụp đổ! Bạn rơi vào một hầm ngục bí ẩn...{RESET}")
    slow_print(f"{BRIGHT_YELLOW}Bạn phải chiến thắng 5 đợt quái vật để thoát ra và nhận phần thưởng!{RESET}")
    slow_print(f"{BRIGHT_RED}Cảnh báo: Máu và Mana sẽ không được hồi phục giữa các trận chiến.{RESET}")

    for wave in range(1, 6):
        sep_line(">", f"Hầm ngục - Đợt {wave}/5")

        # Đợt cuối cùng là một mini-boss
        if wave == 5:
            slow_print(f"{BRIGHT_MAGENTA}Một bóng đen lướt tới. Một Thợ Săn Anh Hùng đã tìm thấy bạn!{RESET}")
            monster = generate_hero_hunter(player['level'], region)
        else:
            # Độ khó của quái vật tăng theo từng đợt
            monster_level = player['level'] + wave - 1
            monster = generate_monster(
                player_level=monster_level,
                region=region,
                is_elite_allowed=(wave >= 3), # Quái tinh anh có thể xuất hiện từ đợt 3
                game_mode='conquest' # Quái vật trong hầm ngục luôn thông minh hơn
            )

        # Bắt đầu trận chiến
        winner = battle(player, monster, region, loot_callback=None) # Không nhặt đồ giữa các đợt

        if winner == 'monster':
            slow_print(f"\n{BRIGHT_RED}Bạn đã gục ngã trong hầm ngục... Thất bại bao trùm.{RESET}")
            # Có thể thêm các hình phạt khác ở đây, ví dụ: mất một ít vàng
            return # Kết thúc sự kiện

    # Nếu người chơi chiến thắng cả 5 đợt
    sep_line("★", "CHIẾN THẮNG HẦM NGỤC")
    slow_print(f"{BRIGHT_YELLOW}Bạn đã vượt qua thử thách của Hầm ngục Hỗn Loạn!{RESET}")

    # Phần thưởng
    gold_reward = random.randint(300, 600)
    essence_reward = random.randint(50, 100)
    player['gold'] += gold_reward
    player['essence'] += essence_reward
    slow_print(f"  -> {BRIGHT_YELLOW}Nhận được {gold_reward} Vàng và {essence_reward} Tinh chất!{RESET}")

    # Phần thưởng vật phẩm đặc biệt
    slow_print(f"  -> {BRIGHT_MAGENTA}Một chiếc rương báu xuất hiện...{RESET}")
    guaranteed_loot = get_random_loot(player, min_rarity='rare') # Đảm bảo ít nhất là đồ Hiếm
    if guaranteed_loot and loot_callback:
        loot_callback(player, None, guaranteed_loot)

    slow_print("\nLối ra khỏi hầm ngục đã mở, bạn trở lại cuộc hành trình của mình.")