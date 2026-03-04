import time
import random
from utils.display import slow_print, sep_line, BRIGHT_MAGENTA, BRIGHT_YELLOW, BRIGHT_RED, RESET, ITALIC, BRIGHT_CYAN, BRIGHT_GREEN
from player.classes import create_player, PLAYER_CLASSES

class GameConsoleUI:
    def __init__(self, game):
        self.game = game

    def _display_boxed_header(self, title, color=BRIGHT_MAGENTA):
        """Hiển thị tiêu đề trong một chiếc hộp đẹp mắt."""
        line = "═" * (len(title) + 2)
        print(f"\n{color}╔{line}╗")
        print(f"║ {title} ║")
        print(f"╚{line}╝{RESET}")

    def _show_save_load_menu(self, mode='load'):
        """Hiển thị menu để chọn slot lưu hoặc tải."""
        action_text = "Tải từ" if mode == 'load' else "Lưu vào"
        while True:
            self._display_boxed_header(f"CHỌN SLOT ĐỂ {action_text.upper()}", BRIGHT_CYAN)
            slots_info = self.game._get_save_slots_info()
            for i, info in slots_info.items():
                print(f"  {i}. {info}")
            print("  4. Quay lại")

            try:
                choice = int(input("Nhập lựa chọn của bạn: "))
                if 1 <= choice <= 3:
                    if mode == 'load':
                        success, message = self.game._load_game(choice)
                        slow_print(message)
                        return success
                    else: # mode == 'save'
                        success, message = self.game._save_game(choice)
                        slow_print(message)
                        return success
                elif choice == 4:
                    return False # Người dùng chọn quay lại
                else:
                    slow_print("Lựa chọn không hợp lệ.")
            except ValueError:
                slow_print("Vui lòng nhập một số.")

    def _run_shop_menu(self):
        """Hiển thị menu cửa hàng để người chơi bán đồ."""
        from utils.display import display_item_info
        from loot.system import CONSUMABLES, SHOP_ITEMS, get_random_loot

        shop_consumables = [item.copy() for item in CONSUMABLES if item['name'] in SHOP_ITEMS]
        for item in shop_consumables:
            item['price'] = {'common': 25, 'uncommon': 50}.get(item['rarity'], 25)

        shop_equipment = []
        num_random_items = 3
        price_map = {'common': 20, 'uncommon': 75, 'rare': 250, 'epic': 1000, 'legendary': 5000}

        for _ in range(num_random_items):
            random_item = get_random_loot(self.game.player, min_rarity='common')
            rarity = random_item.get('rarity', 'common')
            random_item['price'] = price_map.get(rarity, 20)
            shop_equipment.append(random_item)

        shop_items = shop_consumables + shop_equipment

        while True:
            self._display_boxed_header("CỬA HÀNG", BRIGHT_GREEN)
            print(f"Số Vàng hiện tại: {BRIGHT_YELLOW}{self.game.player.get('gold', 0)}{RESET}")
            print("\n  1. Mua Vật phẩm")
            print("  2. Bán Trang bị")
            print("  3. Quay lại")
            
            main_choice = input("Nhập lựa chọn của bạn: ")

            if main_choice == '1': # Mua đồ
                while True:
                    print("\n--- Mua Vật phẩm ---")
                    for i, item in enumerate(shop_items):
                        print(f"  {i+1}. {item['name']} - Giá: {BRIGHT_YELLOW}{item['price']} Vàng{RESET}")
                        display_item_info(item)
                    print(f"  {len(shop_items) + 1}. Quay lại")
                    
                    try:
                        buy_choice = int(input("Chọn vật phẩm để mua: "))
                        if 1 <= buy_choice <= len(shop_items):
                            item_to_buy = shop_items[buy_choice - 1]
                            if self.game.player.get('gold', 0) >= item_to_buy['price']:
                                self.game.player['gold'] -= item_to_buy['price']
                                if item_to_buy['type'] == 'consumable':
                                    effect = item_to_buy['effect']
                                    self.game.player['consumables'][effect] = self.game.player['consumables'].get(effect, 0) + 1
                                elif item_to_buy['type'] == 'equipment':
                                    slow_print(f"{BRIGHT_YELLOW}[LOOT] Nhặt được vật phẩm!{RESET}")
                                    display_item_info(item_to_buy)
                                    message = self.game._loot_callback(self.game.player, None, item_to_buy)
                                    if message: slow_print(message)
                                shop_items.pop(buy_choice - 1)
                                slow_print(f"\n{BRIGHT_GREEN}Bạn đã mua {item_to_buy['name']}!{RESET}")
                            else:
                                slow_print(f"{BRIGHT_RED}Không đủ Vàng!{RESET}")
                        elif buy_choice == len(shop_items) + 1:
                            break
                    except (ValueError, IndexError):
                        slow_print("Lựa chọn không hợp lệ.")

            elif main_choice == '2': # Bán đồ
                while True:
                    inventory = self.game.player.get('inventory', [])
                    if not inventory:
                        slow_print("\nKho đồ của bạn trống trơn!")
                        break

                    print("\n--- Bán Trang bị ---")
                    rarity_value = {'common': 5, 'uncommon': 15, 'rare': 50, 'epic': 150, 'legendary': 400}
                    for i, item in enumerate(inventory):
                        price = rarity_value.get(item.get('rarity', 'common'), 5)
                        print(f"  {i+1}. {item['name']} ({item.get('rarity', 'common')}) - Giá bán: {BRIGHT_YELLOW}{price} Vàng{RESET}")
                    print(f"  {len(inventory) + 1}. Quay lại")
                    
                    try:
                        sell_choice = int(input("Chọn vật phẩm để bán: "))
                        if 1 <= sell_choice <= len(inventory):
                            item_to_sell = inventory[sell_choice - 1]
                            price = rarity_value.get(item_to_sell.get('rarity', 'common'), 5)
                            self.game.player['gold'] = self.game.player.get('gold', 0) + price
                            inventory.pop(sell_choice - 1)
                            slow_print(f"\n{BRIGHT_GREEN}Bạn đã bán {item_to_sell['name']} và nhận được {price} Vàng!{RESET}")
                        elif sell_choice == len(inventory) + 1:
                            break
                    except (ValueError, IndexError):
                        slow_print("Lựa chọn không hợp lệ.")
            
            elif main_choice == '3':
                break
            else:
                slow_print("Lựa chọn không hợp lệ.")

    def _run_dismantle_menu(self):
        """Hiển thị menu để người chơi phân giải vật phẩm."""
        while True:
            self._display_boxed_header("PHÂN GIẢI VẬT PHẨM", BRIGHT_RED)
            inventory = self.game.player.get('inventory', [])
            if not inventory:
                slow_print("\nKho đồ của bạn trống trơn!")
                input("Nhấn Enter để quay lại...")
                break

            print("\n--- Chọn vật phẩm từ kho để phân giải ---")
            rarity_value = {'common': (1, 5), 'uncommon': (5, 15), 'rare': (20, 50), 'epic': (80, 150), 'legendary': (200, 400)}
            essence_value = {'common': 1, 'uncommon': 2, 'rare': 5, 'epic': 10, 'legendary': 25}

            for i, item in enumerate(inventory):
                rarity = item.get('rarity', 'common')
                gold_range = rarity_value.get(rarity, (1, 5))
                essence = essence_value.get(rarity, 1)
                print(f"  {i+1}. {item['name']} ({rarity}) - Nhận: {gold_range[0]}-{gold_range[1]} Vàng, {essence} Tinh chất")
            print(f"  {len(inventory) + 1}. Quay lại")

            try:
                choice = int(input("Nhập lựa chọn: "))
                if 1 <= choice <= len(inventory):
                    item_to_dismantle = inventory.pop(choice - 1)
                    rarity = item_to_dismantle.get('rarity', 'common')
                    gold_gain = random.randint(*rarity_value.get(rarity, (1,5)))
                    essence_gain = essence_value.get(rarity, 1)
                    self.game.player['gold'] += gold_gain
                    self.game.player['essence'] += essence_gain
                    unique_stat_gain = 0.001 * {'common': 1, 'uncommon': 2, 'rare': 5, 'epic': 15, 'legendary': 50}.get(rarity, 1)
                    from player.classes import get_base_class
                    base_class = get_base_class(self.game.player['class'])
                    unique_stat_map = {'Chiến binh': 'rage_power', 'Pháp sư': 'arcane_mastery', 'Sát thủ': 'shadow_affinity', 'Cung Thủ': 'precision', 'Mục sư': 'divinity', 'Triệu hồi sư': 'pact_strength', 'Nhà Nguyền Rủa': 'curse_intensity', 'Chiến Binh Cổ Ngữ': 'rune_attunement'}
                    stat_to_gain = unique_stat_map.get(base_class)
                    if stat_to_gain:
                        self.game.player[stat_to_gain] = self.game.player.get(stat_to_gain, 1.0) + unique_stat_gain
                    slow_print(f"\n{BRIGHT_GREEN}Đã phân giải {item_to_dismantle['name']}, nhận được {gold_gain} Vàng, {essence_gain} Tinh chất và một chút sức mạnh đặc thù!{RESET}")
                    input("Nhấn Enter để tiếp tục...")
                elif choice == len(inventory) + 1:
                    break
            except (ValueError, IndexError):
                slow_print("Lựa chọn không hợp lệ.")

    def _choose_player_class(self):
        from player.classes import CLASS_ARCHETYPES

        slow_print("Chọn vai trò của bạn:")
        archetypes = list(CLASS_ARCHETYPES.keys())
        for i, archetype_name in enumerate(archetypes):
            print(f"  {BRIGHT_YELLOW}{i+1}. {archetype_name}{RESET}")

        archetype_choice = -1
        while archetype_choice < 1 or archetype_choice > len(archetypes):
            try:
                raw_choice = input(f"Nhập lựa chọn (1-{len(archetypes)}): ")
                archetype_choice = int(raw_choice)
                if archetype_choice < 1 or archetype_choice > len(archetypes):
                    print("Lựa chọn không hợp lệ.")
            except ValueError:
                print("Vui lòng nhập một số.")

        chosen_archetype_name = archetypes[archetype_choice - 1]
        classes_in_archetype = CLASS_ARCHETYPES[chosen_archetype_name]

        slow_print(f"\nChọn một lớp nhân vật trong vai trò '{chosen_archetype_name}':")
        for i, class_name in enumerate(classes_in_archetype):
            data = PLAYER_CLASSES.get(class_name, {})
            description = data.get('description', 'Một chiến binh bí ẩn.')
            print(f"\n  {BRIGHT_YELLOW}{i+1}. {class_name}{RESET}")
            print(f"     └─ {ITALIC}{description}{RESET}")

        class_choice = -1
        while class_choice < 1 or class_choice > len(classes_in_archetype):
            try:
                raw_choice = input(f"Nhập lựa chọn (1-{len(classes_in_archetype)}): ")
                class_choice = int(raw_choice)
                if class_choice < 1 or class_choice > len(classes_in_archetype):
                    print("Lựa chọn không hợp lệ.")
            except ValueError:
                print("Vui lòng nhập một số.")

        chosen_class = classes_in_archetype[class_choice - 1]
        player_name = input("Nhập tên nhân vật của bạn: ") or "Người Hồn"
        self.game.player = create_player(chosen_class, player_name)

    def _run_character_menu(self):
        """Hiển thị menu quản lý trang bị và kho đồ."""
        from player.inventory import equip_item, unequip_item
        from utils.display import display_player_info

        while True:
            self._display_boxed_header("NHÂN VẬT & TRANG BỊ", BRIGHT_CYAN)
            display_player_info(self.game.player)

            print("\n  1. Trang bị vật phẩm từ kho")
            print("  2. Tháo vật phẩm")
            print("  3. Phân giải vật phẩm")
            print("  4. Quay lại")
            choice = input("Nhập lựa chọn của bạn: ")

            if choice == '1':
                inventory = self.game.player.get('inventory', [])
                if not inventory:
                    slow_print("\nKho đồ của bạn trống trơn!")
                    time.sleep(1)
                    continue

                print("\n--- Chọn vật phẩm từ kho để trang bị ---")
                for i, item in enumerate(inventory):
                    print(f"  {i+1}. {item['name']} ({item.get('rarity', 'common')}) - Slot: {item.get('slot', 'N/A')}")
                print(f"  {len(inventory) + 1}. Quay lại")

                try:
                    equip_choice = int(input("Nhập lựa chọn: "))
                    if 1 <= equip_choice <= len(inventory):
                        item_to_equip = self.game.player['inventory'].pop(equip_choice - 1)
                        equip_item(self.game.player, item_to_equip)
                        input("\nNhấn Enter để tiếp tục...")
                    elif equip_choice == len(inventory) + 1:
                        continue
                except (ValueError, IndexError):
                    slow_print("Lựa chọn không hợp lệ.")

            elif choice == '2':
                equipped_items = {slot: item for slot, item in self.game.player.get('equipment', {}).items() if item}
                if not equipped_items:
                    slow_print("\nBạn không đang mặc trang bị nào cả!")
                    time.sleep(1)
                    continue

                print("\n--- Chọn vật phẩm để tháo ---")
                slots = list(equipped_items.keys())
                for i, slot in enumerate(slots):
                    item = equipped_items[slot]
                    print(f"  {i+1}. {slot.title()}: {item['name']} ({item.get('rarity', 'common')})")
                print(f"  {len(slots) + 1}. Quay lại")

                try:
                    unequip_choice = int(input("Nhập lựa chọn: "))
                    if 1 <= unequip_choice <= len(slots):
                        slot_to_unequip = slots[unequip_choice - 1]
                        unequip_item(self.game.player, slot_to_unequip)
                        input("\nNhấn Enter để tiếp tục...")
                    elif unequip_choice == len(slots) + 1:
                        continue
                except (ValueError, IndexError):
                    slow_print("Lựa chọn không hợp lệ.")

            elif choice == '3':
                self._run_dismantle_menu()

            elif choice == '4':
                break

    def _main_loop(self):
        while self.game.round_number <= self.game.max_rounds:
            if self.game.rounds_in_region == 0:
                self._display_boxed_header(f"Đang tiến vào: {self.game.current_region['name']}", BRIGHT_YELLOW)
                slow_print(f"{ITALIC}    {self.game.current_region['description']}{RESET}")

            while True:
                print("\nBạn muốn làm gì tiếp theo?")
                print("  1. Chinh phục (Đối mặt thử thách mới)")
                print("  2. Luyện tập (Farm quái an toàn hơn)")
                print("  3. Nhân vật & Trang bị")
                print("  4. Ghé thăm Cửa hàng")
                print("  5. Lưu game")
                print("  6. Thoát Game")

                raw_choice = input("Nhập lựa chọn của bạn: ").strip()
                if raw_choice in ['1', '2', '3', '4', '5', '6']:
                    choice = int(raw_choice)
                    break
                else:
                    slow_print("Lựa chọn không hợp lệ. Vui lòng nhập một số từ danh sách.")
            
            if choice == 3:
                self._run_character_menu()
                continue
            elif choice == 4:
                self._run_shop_menu()
                continue
            elif choice == 5:
                self._show_save_load_menu(mode='save')
                continue
            elif choice == 6:
                slow_print("Đang thoát game...")
                return # Thoát khỏi vòng lặp _main_loop
            
            player_decision = 'conquer' if choice == 1 else 'farm'
            
            messages, game_over, win_message = self.game.start_round(player_decision)

            for msg in messages:
                if msg: 
                    # Thêm hiển thị loot item nếu có
                    if isinstance(msg, dict) and msg.get('type') == 'equipment':
                        from utils.display import display_item_info
                        slow_print(f"{BRIGHT_YELLOW}[LOOT] Nhặt được vật phẩm!{RESET}")
                        display_item_info(msg)
                    else:
                        slow_print(msg)

            if game_over:
                if win_message:
                    sep_line()
                    slow_print(win_message)
                    sep_line()
                break
        
        slow_print(f"\n{self.game.player['name']} kết thúc phiên đấu trường sau {self.game.round_number-1} vòng.")

    def start(self):
        """Hiển thị menu chính khi bắt đầu game."""
        self._display_boxed_header("DARK HORROR — ĐẤU TRƯỜNG QUÁI DỊ AI")
        while True:
            print("\n--- MENU CHÍNH ---")
            print("  1. Game Mới")
            print("  2. Tải Game")
            print("  3. Thoát")
            choice = input("Nhập lựa chọn của bạn: ")

            if choice == '1':
                self._choose_player_class()
                self._main_loop()
                break
            elif choice == '2':
                if self._show_save_load_menu(mode='load'):
                    self._main_loop()
                    break
                else:
                    continue
            elif choice == '3':
                slow_print("Tạm biệt!")
                break
            else:
                slow_print("Lựa chọn không hợp lệ, vui lòng nhập lại.")

    def run(self):
        self.start()