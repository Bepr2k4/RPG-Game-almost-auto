import sys
import os
import time

# logic: Add project root to Python Path to ensure all modules are discoverable.
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)
from player.classes import create_player, level_up, PLAYER_CLASSES, get_xp_for_level, gain_skill_xp
from monster.generation import generate_monster, generate_boss, generate_hero_hunter
from combat.battle import battle
from loot.system import get_random_loot
from combat.status_effects import apply_status_effect
import pickle
from data.regions import ARENA_REGIONS
import random
from utils.helper import roll_chance, clamp
from utils.display import BRIGHT_RED, BRIGHT_GREEN, BRIGHT_YELLOW, BRIGHT_CYAN, BRIGHT_MAGENTA, ITALIC, RESET, slow_print, sep_line

# logic: Chance (0.1%) for an overleveled monster to appear, increasing difficulty.
OVERLEVELED_MONSTER_CHANCE = 0.001

# logic: Template for save file names, using slot number.
SAVE_FILE_TEMPLATE = "savegame_{}.pkl"
# logic: File name for storing legendary player data.
LEGENDS_FILE = "legends.pkl"

# logic: Global instance of the Game class, accessible by other modules.
game_instance = None

class Game:
    def __init__(self):
        self.player = None
        self.round_number = 1
        self.monsters_defeated = 0
        self.region_list = list(ARENA_REGIONS.values())
        self.current_region_index = 0
        self.current_region = self.region_list[self.current_region_index]
        self.rounds_in_region = 0
        # logic: Stores names of defeated bosses to prevent re-spawning the same boss.
        self.bosses_defeated = set()
        self.max_rounds = 999
        self.rounds_per_region = 5
        self.difficulty_increase_interval = 10
        # logic: Player level required to unlock Dungeon Mode.
        self.dungeon_unlocked_level = 10
        # logic: Counter for consecutive farming rounds; influences mini-boss spawn.
        self.farm_rounds = 0
        # logic: Number of farm rounds before a Hero Hunter mini-boss is triggered.
        self.hero_hunter_threshold = 5
        self.loaded_slot = None
        # logic: Probability (25%) of a random event occurring after a farm round.
        self.random_event_chance = 0.25

    def _loot_callback(self, player, monster, loot_item):
        from player.ai import ai_decide_loot
        from player.inventory import equip_item

        # logic: AI decides the best action for the loot item based on player's current state and needs.
        ai_action = ai_decide_loot(player, loot_item)

        if ai_action == 'use_immediately':
            from combat.action_handler import execute_action
            # logic: Immediately applies the loot effect to the player if the AI decides to use it.
            execute_action(player, player, loot_item['effect'], region=None, actor_type='PLAYER')
            return f"Đã sử dụng ngay {loot_item['name']}."
        if ai_action == 'equip':
            equip_item(player, loot_item)
            return None
        elif ai_action == 'learn':
            skill_name = loot_item.get('skill_name')
            if skill_name:
                # logic: Adds the new skill to the player's skill list with initial level and XP.
                player['skills'].append({'name': skill_name, 'level': 1, 'xp': 0, 'usage_priority_counter': 5})
                return f"{BRIGHT_GREEN}[KỸ NĂNG MỚI] {player['name']} đã học được kỹ năng: {skill_name}!{RESET}"
        elif ai_action == 'gain_skill_xp':
            skill_name = loot_item.get('skill_name')
            return gain_skill_xp(player, skill_name, 10)
        elif ai_action == 'store':
            player['inventory'].append(loot_item)
            return f"Đã cất {loot_item['name']} vào kho đồ."
        elif ai_action == 'dismantle':
            # thuật toán: Calculate gold and essence gain based on random range.
            gold_gain = random.randint(1, 5)
            essence_gain = 1 
            player['gold'] = player.get('gold', 0) + gold_gain
            player['essence'] = player.get('essence', 0) + essence_gain
            # thuật toán: Calculate unique stat gain based on item rarity.
            unique_stat_gain = 0.001 * {'common': 1, 'uncommon': 2, 'rare': 5, 'epic': 15, 'legendary': 50}.get(loot_item.get('rarity', 'common'), 1)
            from player.classes import get_base_class
            base_class = get_base_class(player['class'])
            unique_stat_map = {'Chiến binh': 'rage_power', 'Pháp sư': 'arcane_mastery', 'Sát thủ': 'shadow_affinity', 'Cung Thủ': 'precision', 'Mục sư': 'divinity', 'Triệu hồi sư': 'pact_strength', 'Nhà Nguyền Rủa': 'curse_intensity', 'Chiến Binh Cổ Ngữ': 'rune_attunement'}
            stat_to_gain = unique_stat_map.get(base_class)
            if stat_to_gain:
                player[stat_to_gain] = player.get(stat_to_gain, 1.0) + unique_stat_gain
                stat_name_map = {'rage_power': 'Sức mạnh Nộ', 'arcane_mastery': 'Bậc thầy Bí ẩn', 'shadow_affinity': 'Thân thuộc Bóng tối', 'precision': 'Độ chính xác', 'divinity': 'Thần tính', 'pact_strength': 'Sức mạnh Giao ước', 'curse_intensity': 'Cường độ Nguyền rủa', 'rune_attunement': 'Đồng điệu Cổ ngữ'}
                display_stat_name = stat_name_map.get(stat_to_gain, stat_to_gain)
            return f"  -> Đã phân giải {loot_item['name']}, nhận được {gold_gain} Vàng, {essence_gain} Tinh chất và +{unique_stat_gain:.4f} {display_stat_name}."
        elif ai_action == 'ignore':
            # logic: Disregards the loot item.
            return f"Đã bỏ qua {loot_item['name']}."
        return None

    def _get_save_slots_info(self):
        # logic: Retrieves information from save files to display to the player, allowing selection of a save slot.
        slots_info = {}
        # logic: Iterates through potential save slots (1 to 3).
        for i in range(1, 4):
            filename = SAVE_FILE_TEMPLATE.format(i)
            try:
                with open(filename, 'rb') as f:
                    game_state = pickle.load(f)
                    player_info = game_state.get('player')
                    if player_info:
                        slots_info[i] = f"{player_info['name']} - Lv.{player_info['level']} {player_info['class']} (Vòng {game_state.get('round_number', 1)})"
                    else:
                        slots_info[i] = "[Slot Trống]"
            except (FileNotFoundError, EOFError):
                slots_info[i] = "[Slot Trống]"
        return slots_info

    def _save_game(self, slot):
        # logic: Saves the current game state, including player data and session progress, to a specified slot.
        if not self.player:
            return False, f"\n{BRIGHT_RED}Không có dữ liệu game để lưu!{RESET}"
        
        filename = SAVE_FILE_TEMPLATE.format(slot)
        game_state = {
            'player': self.player,
            'round_number': self.round_number,
            'monsters_defeated': self.monsters_defeated,
            'current_region_index': self.current_region_index,
            'rounds_in_region': self.rounds_in_region,
            'farm_rounds': self.farm_rounds,
            # logic: Include defeated bosses in save state to maintain game progression.
            'bosses_defeated': self.bosses_defeated,
        }
        try:
            with open(filename, 'wb') as f:
                pickle.dump(game_state, f)
            return True, f"\n{BRIGHT_GREEN}Đã lưu game thành công vào Slot {slot}!{RESET}"
        except Exception as e:
            return False, f"\n{BRIGHT_RED}Lỗi khi lưu game: {e}{RESET}"
            
    def _load_game(self, slot):
        # logic: Loads the game state from a specified slot, restoring player data and session progress.
        filename = SAVE_FILE_TEMPLATE.format(slot)
        try:
            with open(filename, 'rb') as f:
                game_state = pickle.load(f)
            self.player = game_state['player']
            self.round_number = game_state.get('round_number', 1)
            self.monsters_defeated = game_state.get('monsters_defeated', 0)
            self.current_region_index = game_state.get('current_region_index', 0)
            self.rounds_in_region = game_state.get('rounds_in_region', 0)
            self.farm_rounds = game_state.get('farm_rounds', 0)
            # logic: Load defeated bosses to correctly track game progression and boss availability.
            self.bosses_defeated = game_state.get('bosses_defeated', set())

            # logic: Ensures backward compatibility by initializing new player data fields if they don't exist in older save files.
            if 'consumables' not in self.player:
                self.player['consumables'] = {}

            self.current_region = self.region_list[self.current_region_index]
            # logic: Stores the slot number from which the game was loaded.
            self.loaded_slot = slot
            return True, f"\n{BRIGHT_GREEN}Đã tải game thành công từ Slot {slot}! Chào mừng trở lại, {self.player['name']}!{RESET}"
        except FileNotFoundError:
            return False, f"\n{BRIGHT_YELLOW}Slot {slot} trống hoặc không tồn tại.{RESET}"
        except Exception as e:
            return False, f"\n{BRIGHT_RED}Lỗi khi tải game từ Slot {slot}: {e}.{RESET}"

    def _enshrine_hero(self):
        # note: Lưu trạng thái cuối cùng của người chơi vào danh sách các huyền thoại.
        try:
            with open(LEGENDS_FILE, 'rb') as f:
                legends = pickle.load(f)
        except (FileNotFoundError, EOFError):
            legends = []
        
        legends.append(self.player)
        with open(LEGENDS_FILE, 'wb') as f:
            pickle.dump(legends, f)
        return f"\n{BRIGHT_MAGENTA}*** Tên của {self.player['name']} đã được khắc vào Đền Đài Huyền Thoại! ***{RESET}"

    def _handle_level_up(self, player, monster, xp_reward):
        # note: Xử lý việc người chơi nhận điểm kinh nghiệm và thăng cấp nếu đủ điều kiện.
        self.player['exp'] += xp_reward
        messages = [f"\n{BRIGHT_YELLOW}{self.player['name']} nhận được {xp_reward} EXP.{RESET}"]
        while self.player['exp'] >= get_xp_for_level(self.player['level']):
            self.player['exp'] -= get_xp_for_level(self.player['level'])
            messages.append(level_up(self.player))
        return messages

    def _update_region(self):
        # note: Cập nhật khu vực hiện tại của trò chơi sau khi hoàn thành một số vòng đấu nhất định.
        self.rounds_in_region += 1
        if self.rounds_in_region >= self.rounds_per_region:
            self.current_region_index = (self.current_region_index + 1) % len(self.region_list)
            self.current_region = self.region_list[self.current_region_index]
            self.rounds_in_region = 0

    def start_round(self, player_decision):
        # note: Bắt đầu một vòng đấu mới, xác định quái vật và xử lý các sự kiện dựa trên lựa chọn của người chơi.
        messages = []
        game_over = False
        # logic: Xác định chế độ chơi (chinh phục hoặc luyện tập).
        farm_mode = (player_decision == 'farm')

        if farm_mode:
            self.farm_rounds += 1
            messages.append(f"[AI] {self.player['name']} cảm thấy cần cẩn trọng và quyết định luyện tập thêm. (Vòng farm liên tiếp: {self.farm_rounds})")
        else:
            # logic: Đặt lại số vòng luyện tập liên tiếp nếu người chơi chọn chế độ chinh phục.
            self.farm_rounds = 0
            messages.append(f"--- Vòng {self.round_number}: Tiếp tục chinh phục ---")

            # note: Xử lý việc tạo quái vật dựa trên chế độ chơi, vòng đấu, và cấp độ người chơi.
            # thuật toán: Hệ thống cấp độ quái vật kết hợp giữa cấp độ người chơi và khoảng cấp độ của vùng hiện tại.
            # note: Lấy khoảng cấp độ tối thiểu và tối đa của vùng hiện tại.
            region_min_level = self.current_region.get('min_level', 1)
            region_max_level = self.current_region.get('max_level', 99)
            # note: Cấp độ hiệu quả của quái vật được điều chỉnh theo cấp độ người chơi nhưng không vượt quá giới hạn của vùng.
            monster_effective_level = clamp(self.player['level'], region_min_level, region_max_level)
            
            # logic: Kiểm tra xem có nên triệu hồi "Thợ Săn Anh Hùng" hay không (nếu đang farm và đủ điều kiện).
            if farm_mode and self.farm_rounds >= self.hero_hunter_threshold and self.player['level'] >= 8:
                messages.append(f"!!! CẢNH BÁO: Một Thợ Săn Anh Hùng đã xuất hiện để trừng phạt kẻ farm! !!!")
                monster = generate_hero_hunter(self.player['level'], self.current_region)
                # logic: Thợ Săn Anh Hùng mang lại gấp đôi EXP thưởng.
                monster['xp_reward'] = int(monster.get('xp_reward', 100) * 2)
                # logic: Đặt lại bộ đếm vòng farm sau khi đối mặt với mini-boss.
                self.farm_rounds = 0
            # logic: Kiểm tra xem có nên triệu hồi Boss vùng hay không (mỗi 10 vòng).
            elif self.round_number % 10 == 0:
                messages.append(f"!!! CẢNH BÁO: BOSS ĐÃ XUẤT HIỆN !!!")
                # note: Đảm bảo Boss được tạo ra thuộc về vùng hiện tại hoặc một vùng ngẫu nhiên chưa bị đánh bại.
                boss_name_for_region = f"Kẻ Gác {self.current_region['name']}"
                if boss_name_for_region in self.bosses_defeated:
                    messages.append(f"Boss của vùng này đã bị hạ, một Kẻ Gác khác từ vùng đất chưa được khám phá xuất hiện!")
                    # logic: Chọn một vùng ngẫu nhiên mà boss chưa bị đánh bại.
                    unbeaten_regions = [r for r in self.region_list if f"Kẻ Gác {r['name']}" not in self.bosses_defeated]
                    chosen_region_for_boss = random.choice(unbeaten_regions) if unbeaten_regions else self.current_region
                    monster = generate_boss(self.player['level'], chosen_region_for_boss)
                else:
                    monster = generate_boss(self.player['level'], self.current_region)
            # logic: Có cơ hội nhỏ gặp quái vật vượt cấp (chỉ trong chế độ chinh phục).
            elif not farm_mode and roll_chance(OVERLEVELED_MONSTER_CHANCE):
                over_leveled_modifier = random.randint(5, 10)
                monster_effective_level += over_leveled_modifier
                messages.append(f"!!! CẢNH BÁO: Một thực thể vượt xa cấp độ của bạn đã xuất hiện! !!!")
                monster = generate_monster(max(1, monster_effective_level), self.current_region, is_overleveled=True)
            # logic: Tạo quái vật thông thường.
            else:
                # note: Trong chế độ "Farm", chỉ tạo quái vật thông thường (không phải tinh anh hoặc vượt cấp). Chế độ "Chinh phục" cho phép gặp quái vật tinh anh/vượt cấp.
                monster = generate_monster(max(1, monster_effective_level), self.current_region, is_elite_allowed=(not farm_mode))
            
            messages.append(f"Xuất hiện quái vật: {monster['name']} — {monster['type']} {monster['form']}")
            messages.append(f"Khả năng: {monster['ability']} — {monster['ability_desc']}")
            
            # logic: Thực hiện trận chiến giữa người chơi và quái vật.
            battle(self.player, monster, self.current_region, self._loot_callback)
            
            if self.player['hp'] <= 0:
                messages.append(f"\n{BRIGHT_RED}{self.player['name']} thất bại trong đấu trường quái dị...{RESET}")
                # logic: Nếu người chơi thua boss, boss sẽ được thêm lại vào danh sách boss chưa bị đánh bại để có thể thử lại.
                if monster.get('is_boss'):
                    self.bosses_defeated.discard(monster['name'])
                
                # note: Xóa file save của người chơi nếu họ thua, tượng trưng cho cái chết vĩnh viễn.
                if self.loaded_slot is not None and os.path.exists(SAVE_FILE_TEMPLATE.format(self.loaded_slot)):
                    os.remove(SAVE_FILE_TEMPLATE.format(self.loaded_slot))
                    messages.append(f"{BRIGHT_RED}Dữ liệu của bạn tại Slot {self.loaded_slot} đã bị xóa vĩnh viễn!{RESET}")
                game_over = True
                return messages, game_over, None # No win message

            # logic: Tính toán và áp dụng phần thưởng kinh nghiệm sau khi thắng trận.
            base_xp_reward = monster.get('xp_reward', 50)
            final_xp_reward = base_xp_reward
            # logic: Áp dụng hiệu ứng tăng EXP nếu người chơi có.
            if 'exp_boost' in self.player.get('status', {}):
                boost_value = self.player['status']['exp_boost'].get('value', 0)
                final_xp_reward = int(base_xp_reward * (1 + boost_value))
                messages.append(f"[EXP BOOST] {self.player['name']} nhận thêm {int(boost_value * 100)}% EXP!")


            # logic: Xử lý hồi phục và các hiệu ứng sau trận đấu.
            # note: Xử lý khả năng học kỹ năng Huyết Thống từ quái vật nếu có.
            bloodline_skill = monster.get('bloodline_skill_to_learn')
            if bloodline_skill:
                from player.ai import ai_decide_learn_bloodline_skill
                known_skills = {s['name'] for s in self.player.get('skills', [])}
                if bloodline_skill['name'] not in known_skills:
                    messages.append(f"[HUYẾT THỐNG] {self.player['name']} hấp thụ sức mạnh từ {monster['name']} và có thể học được kỹ năng mới: {bloodline_skill['name']}!")
                    # logic: AI quyết định có học kỹ năng huyết thống mới hay không.
                    if ai_decide_learn_bloodline_skill(self.player, bloodline_skill):
                        if 'bloodline_skills' not in self.player:
                            self.player['bloodline_skills'] = []
                        # note: Thêm kỹ năng mới vào danh sách kỹ năng của người chơi, bao gồm các thuộc tính đặc biệt của kỹ năng huyết thống.
                        if bloodline_skill['name'] not in [s['name'] for s in self.player['skills']]: # type: ignore
                            new_skill_obj = {'name': bloodline_skill['name'], 'level': 1, 'xp': 0, 'effect_tag': bloodline_skill['effect_tag'], 'is_bloodline_skill': True, 'usage_priority_counter': 5}
                            self.player['skills'].append(new_skill_obj)
                            self.player['bloodline_skills'].append(new_skill_obj) # type: ignore

            # logic: Hồi phục một phần HP và Mana sau trận chiến để người chơi có thể tiếp tục.
            # note: Hồi 25% máu tối đa để duy trì giá trị của vật phẩm hồi máu.
            heal_amount = int(self.player['max_hp'] * 0.25)
            # note: Hồi 30% mana tối đa.
            mana_regen_amount = int(self.player.get('max_mana', 0) * 0.30)
            self.player['hp'] = clamp(self.player['hp'] + heal_amount, 0, self.player['max_hp'])
            self.player['mana'] = clamp(self.player.get('mana', 0) + mana_regen_amount, 0, self.player.get('max_mana', 0))
            messages.append(f"{self.player['name']} nghỉ ngơi, hồi phục {heal_amount} HP.")
            if mana_regen_amount > 0:
                messages.append(f"{self.player['name']} thiền định, hồi phục {mana_regen_amount} Mana.")

            # logic: Xóa các hiệu ứng trạng thái tạm thời, chỉ giữ lại các hiệu ứng vĩnh viễn.
            self.player['status'] = {k: v for k, v in self.player.get('status', {}).items() if v.get('permanent', False)}
            messages.append(f"Máu hiện tại: ({self.player['hp']}/{self.player['max_hp']})")
            
            # logic: Có cơ hội kích hoạt sự kiện ngẫu nhiên sau các vòng farm.
            if farm_mode and roll_chance(self.random_event_chance):
                messages.extend(self._trigger_random_event())

            messages.extend(self._handle_level_up(self.player, monster, final_xp_reward))
            if not farm_mode:
                self.round_number += 1
                self.monsters_defeated += 1
                self._update_region()
            
            # note: Ghi lại boss đã bị hạ để theo dõi tiến trình và tránh tạo lại.
            if monster.get('is_boss'):
                self.bosses_defeated.add(monster['name'])

            # logic: Có cơ hội kích hoạt sự kiện Hầm ngục sau các trận chinh phục.
            # note: Chế độ Chinh phục có tỉ lệ cao hơn để kích hoạt sự kiện Hầm ngục.
            if not farm_mode and roll_chance(0.15):
                from monster.dungeon import start_dungeon_event
                start_dungeon_event(self.player, self.current_region, self._loot_callback)

            # logic: Kiểm tra điều kiện chiến thắng chính của trò chơi.
            win_message = None
            if self.monsters_defeated >= 100 or len(self.bosses_defeated) == len(self.region_list):
                win_message = ""
                if len(self.bosses_defeated) == len(self.region_list):
                    win_message += f"{BRIGHT_MAGENTA}*** {self.player['name']} đã đánh bại tất cả các Kẻ Gác và thống trị đấu trường quái dị! ***{RESET}\n"
                else:
                    win_message += f"{BRIGHT_MAGENTA}*** {self.player['name']} đã đánh bại 100 quái vật và chinh phục đấu trường quái dị! ***{RESET}\n"
                win_message += self._enshrine_hero() + "\n"
                win_message += f"{BRIGHT_YELLOW}Bạn đã chứng minh sức mạnh và sự kiên trì của mình!{RESET}\n"
                
                # note: Xóa file save sau khi chiến thắng, vì người chơi đã trở thành huyền thoại.
                if self.loaded_slot is not None:
                    os.remove(SAVE_FILE_TEMPLATE.format(self.loaded_slot))
                    win_message += f"{BRIGHT_MAGENTA}Hành trình của bạn đã kết thúc. Dữ liệu tại Slot {self.loaded_slot} đã được chuyển hóa thành một huyền thoại vĩnh cửu!{RESET}"
                game_over = True
        
            return messages, game_over, win_message

    def _event_trap(self):
        # note: Xử lý sự kiện người chơi rơi vào bẫy, gây sát thương nhỏ và nhận một chút EXP.
        self.player['exp'] += 2
        trap_damage = int(self.player['max_hp'] * 0.1)
        self.player['hp'] = clamp(self.player['hp'] - trap_damage, 0, self.player['max_hp'])
        return [f"{BRIGHT_RED}[SỰ KIỆN] {self.player['name']} rơi vào một Cạm bẫy bí ẩn!{RESET}",
                f"  -> Mất {trap_damage} HP! ({self.player['hp']}/{self.player['max_hp']} HP){RESET}"]

    def _event_merchant(self):
        # note: Xử lý sự kiện gặp thương nhân, cho phép người chơi mua vật phẩm hoặc từ chối.
        messages = [f"{BRIGHT_YELLOW}[SỰ KIỆN] Một Thương nhân du hành xuất hiện!{RESET}"]
        merchant_item = get_random_loot(self.player, min_rarity='rare')
        if ai_decide_merchant_deal(self.player, merchant_item):
            self.player['exp'] += 5
            messages.append(self._loot_callback(self.player, None, merchant_item))
        else:
            messages.append(f"  -> {self.player['name']} đã từ chối lời đề nghị của thương nhân.{RESET}")
        return messages

    def _event_essence_merchant(self):
        # note: Xử lý sự kiện gặp thương nhân Tinh chất đặc biệt, cung cấp vật phẩm hiếm đổi lấy EXP.
        messages = [f"{BRIGHT_MAGENTA}[SỰ KIỆN ĐẶC BIỆT] Một Thương nhân Tinh chất bí ẩn xuất hiện từ bóng tối!{RESET}"]
        essence_item = get_random_loot(self.player, min_rarity='epic')
        from player.ai import ai_decide_essence_deal
        if ai_decide_essence_deal(self.player, essence_item):
            self.player['exp'] += 20
            messages.append(self._loot_callback(self.player, None, essence_item))
        else:
            messages.append(f"  -> {self.player['name']} đã bỏ lỡ một cơ hội hiếm có.{RESET}")
        return messages

    def _event_skillbook(self):
        # note: Xử lý sự kiện người chơi tìm thấy một cổ thư kỹ năng, có thể học hoặc bỏ qua.
        messages = [f"{BRIGHT_CYAN}[SỰ KIỆN] {self.player['name']} tìm thấy một Cổ thư kỹ năng mới!{RESET}"]
        from loot.system import _generate_skillbook
        # logic: _generate_skillbook tự động lọc kỹ năng phù hợp với class người chơi; trả về None nếu không tìm thấy kỹ năng để học.
        new_skillbook = _generate_skillbook(self.player)
        if new_skillbook:
            self.player['exp'] += 10
            messages.append(self._loot_callback(self.player, None, new_skillbook))
        else:
            messages.append(f"  -> Nhưng dường như không có kiến thức nào hữu ích cho {self.player['name']} trong đó.")
        return messages

    def _event_treasure_chest(self):
        # note: Xử lý sự kiện người chơi tìm thấy rương báu, nhận được ngẫu nhiên 1-3 vật phẩm.
        messages = [f"{BRIGHT_YELLOW}[SỰ KIỆN] {self.player['name']} tìm thấy một Rương Báu bị bỏ quên!{RESET}"]
        self.player['exp'] += 15
        num_items = random.randint(1, 3)
        messages.append(f"  -> Bên trong có {num_items} vật phẩm!")
        for _ in range(num_items):
            item = get_random_loot(self.player)
            messages.append(self._loot_callback(self.player, None, item))
        return messages

    def _event_healing_spring(self):
        # note: Xử lý sự kiện người chơi tìm thấy suối hồi phục, hồi máu và loại bỏ các debuff.
        heal_amount = int(self.player['max_hp'] * 0.5)
        self.player['hp'] = clamp(self.player['hp'] + heal_amount, 0, self.player['max_hp'])
        for debuff in ['bleeding', 'burn', 'poison', 'weakened', 'cursed']:
            if debuff in self.player.get('status', {}):
                del self.player['status'][debuff]
        return [f"{BRIGHT_GREEN}[SỰ KIỆN] {self.player['name']} tìm thấy một Suối Nguồn Hồi Phục!{RESET}",
                f"  -> Nước suối trong lành hồi {heal_amount} HP và thanh tẩy các hiệu ứng xấu! ({self.player['hp']}/{self.player['max_hp']} HP){RESET}"]

    def _event_mysterious_altar(self):
        # note: Xử lý sự kiện người chơi gặp bàn thờ bí ẩn, có thể cầu nguyện để nhận hiệu ứng buff hoặc debuff.
        messages = [f"{BRIGHT_MAGENTA}[SỰ KIỆN] {self.player['name']} bắt gặp một Bàn Thờ Bí Ẩn...{RESET}"]
        from player.ai import ai_decide_altar_pray
        if ai_decide_altar_pray(self.player):
            messages.append(f"  -> {self.player['name']} quyết định cầu nguyện và cảm nhận một luồng năng lượng bí ẩn.")
            # logic: Áp dụng hiệu ứng tích cực (crit_boost) hoặc tiêu cực (weakened) ngẫu nhiên.
            if roll_chance(0.6): 
                apply_status_effect(target=self.player, effect='crit_boost', turns=5, actor_type='PLAYER', custom_data={'value': 0.2})
            else: 
                apply_status_effect(target=self.player, effect='weakened', turns=3, actor_type='PLAYER', custom_data={'value': 0.15})
        else:
            messages.append(f"  -> {self.player['name']} cảm thấy có điều không lành và quyết định bỏ qua bàn thờ.{RESET}")
        return messages

    def _event_ghostly_encounter(self):
        # note: Xử lý sự kiện người chơi gặp linh hồn của một huyền thoại đã chết, nhận được buff dựa trên lớp của huyền thoại.
        messages = []
        try:
            with open(LEGENDS_FILE, 'rb') as f_legends:
                legends = pickle.load(f_legends)
            if legends:
                ghost = random.choice(legends)
                messages.append(f"{BRIGHT_CYAN}[SỰ KIỆN] Một bóng ma hiện ra... đó là linh hồn của {ghost['name']}, một {ghost['class']} huyền thoại!{RESET}")
                ghost_class = ghost['class']
                # logic: Áp dụng buff khác nhau tùy thuộc vào lớp của linh hồn huyền thoại.
                if 'Chiến binh' in ghost_class or 'Hộ Vệ' in ghost_class:
                    apply_status_effect(target=self.player, effect='shielded', turns=5, owner=ghost, actor_type='PLAYER', custom_data={'value': 0.2})
                    messages.append(f"  -> 'Hãy vững vàng như núi.' - Linh hồn ban cho bạn một phước lành phòng thủ.{RESET}")
                elif 'Pháp sư' in ghost_class or 'Sát thủ' in ghost_class:
                    apply_status_effect(target=self.player, effect='buffed', turns=5, owner=ghost, actor_type='PLAYER', custom_data={'value': 0.2})
                    messages.append(f"  -> 'Tốc độ và sức mạnh sẽ dẫn lối.' - Linh hồn ban cho bạn một phước lành tấn công.{RESET}")
                else:
                    apply_status_effect(target=self.player, effect='regen', turns=5, owner=ghost, actor_type='PLAYER', custom_data={'value': 0.05})
                    messages.append(f"  -> 'Hãy để dòng chảy sinh mệnh chữa lành cho ngươi.' - Linh hồn ban cho bạn một phước lành hồi phục.{RESET}")
        except (FileNotFoundError, EOFError):
            messages.extend(self._event_treasure_chest())
        return messages

    def _event_skill_challenge(self):
        # note: Xử lý sự kiện người chơi gặp một thử thách kỹ năng. Logic thử thách hiện chưa được triển khai.
        messages = [f"{BRIGHT_MAGENTA}[SỰ KIỆN] {self.player['name']} bắt gặp một Thử thách Kỹ năng bí ẩn!{RESET}"]
        from player.ai import ai_decide_skill_challenge
        challenge_choice = ai_decide_skill_challenge(self.player)
        if challenge_choice:
            pass
        return messages

    def _event_gambler(self):
        # note: Xử lý sự kiện gặp một kẻ cờ bạc, cho phép người chơi đặt cược vàng để thử vận may.
        messages = [f"{BRIGHT_YELLOW}[SỰ KIỆN] Một kẻ trùm mũ bí ẩn vẫy bạn lại, trên tay là 3 chiếc cốc...{RESET}"]
        from player.ai import ai_decide_gamble
        # logic: Tính toán số vàng cược (10% tổng vàng, tối thiểu 10, tối đa 100).
        bet_amount = clamp(int(self.player.get('gold', 0) * 0.1), 10, 100)

        if ai_decide_gamble(self.player, bet_amount):
            self.player['gold'] -= bet_amount
            messages.append(f"  -> {self.player['name']} đặt cược {bet_amount} Vàng và thử vận may!")
            # logic: 40% cơ hội thắng, nhận lại gấp đôi số tiền cược.
            if roll_chance(0.4):
                winnings = bet_amount * 2
                self.player['gold'] += winnings
                messages.append(f"{BRIGHT_GREEN}  -> Thắng! Bạn nhận được {winnings} Vàng!{RESET}")
            else:
                messages.append(f"{BRIGHT_RED}  -> Thua! Bạn đã mất trắng số tiền cược.{RESET}")
        else:
            messages.append(f"  -> {self.player['name']} không tin vào vận may và từ chối lời mời.{RESET}")
        return messages

    def _event_trainer(self):
        # note: Xử lý sự kiện gặp một huấn luyện viên, cho phép người chơi trả vàng để tăng EXP kỹ năng.
        messages = [f"{BRIGHT_CYAN}[SỰ KIỆN] Một bậc thầy võ thuật lang thang đề nghị huấn luyện một kỹ năng cho bạn.{RESET}"]
        from player.ai import ai_decide_training
        # logic: Chi phí huấn luyện tăng theo cấp độ người chơi, giới hạn từ 30 đến 200 vàng.
        training_cost = clamp(self.player['level'] * 15, 30, 200)

        skill_to_train = ai_decide_training(self.player, training_cost)
        if skill_to_train:
            self.player['gold'] -= training_cost
            xp_gain = 25
            messages.append(gain_skill_xp(self.player, skill_to_train, xp_gain))
        else:
            messages.append(f"  -> {self.player['name']} cảm thấy chưa sẵn sàng hoặc không đủ tiền và từ chối.{RESET}")
        return messages

    def _trigger_random_event(self):
        # note: Kích hoạt một sự kiện ngẫu nhiên dựa trên các yếu tố như vùng hiện tại và chế độ chơi.
        from utils.helper import roll_chance
        from loot.system import get_random_loot

        # logic: Danh sách các sự kiện cơ bản có thể xảy ra.
        event_pool = ['trap', 'merchant', 'skillbook', 'treasure_chest', 'healing_spring', 'mysterious_altar', 'gambler', 'trainer']
        # logic: Thêm sự kiện đặc biệt (ghostly_encounter, essence_merchant) vào nhóm sự kiện dựa trên điều kiện và tỷ lệ.
        if self.current_region['name'] == 'Đảo Mộng' and roll_chance(0.3): event_pool.append('ghostly_encounter')
        if roll_chance(0.40):
            event_pool.append('essence_merchant')
        event_type = random.choice(event_pool)

        # logic: Ánh xạ các loại sự kiện với hàm xử lý tương ứng.
        event_handlers = {
            'trap': self._event_trap,
            'merchant': self._event_merchant,
            'essence_merchant': self._event_essence_merchant,
            'skillbook': self._event_skillbook,
            'treasure_chest': self._event_treasure_chest,
            'healing_spring': self._event_healing_spring,
            'mysterious_altar': self._event_mysterious_altar,
            'ghostly_encounter': self._event_ghostly_encounter,
            'skill_challenge': self._event_skill_challenge,
            'gambler': self._event_gambler,
            'trainer': self._event_trainer,
        }

        handler = event_handlers.get(event_type)
        if handler:
            return handler()
        return []

    def _run_dungeon_mode(self):
        # note: Chế độ Hầm ngục: người chơi vượt qua một chuỗi các tầng, mỗi tầng có một quái vật mạnh hơn.
        # note: Phương thức này đang phụ thuộc nhiều vào việc in ra console và cần được tái cấu trúc nếu muốn làm việc với GUI.
        num_floors = 5
        for floor in range(1, num_floors + 1):
            sep_line("~", f" Tầng {floor}/{num_floors} ")
            
            # logic: Tạo quái vật cho tầng hiện tại.
            # logic: Độ khó (cấp độ quái vật) tăng theo số tầng.
            monster_level = self.player['level'] + floor * 2
            if floor == num_floors:
                slow_print(f"{BRIGHT_RED}!!! BOSS CUỐI HẦM NGỤC XUẤT HIỆN !!!{RESET}")
                monster = generate_boss(monster_level, self.current_region)
            else:
                monster = generate_monster(monster_level, self.current_region)

            slow_print(f"Xuất hiện quái vật: {monster['name']} — {monster['type']} {monster['form']}")
            slow_print(f"Khả năng: {monster['ability']} — {monster['ability_desc']}")

            # logic: Thực hiện trận chiến.
            battle(self.player, monster, self.current_region, self._loot_callback)

            # logic: Kiểm tra nếu người chơi bị đánh bại.
            if self.player['hp'] <= 0:
                slow_print(f"\n{BRIGHT_RED}{self.player['name']} đã gục ngã trong hầm ngục...{RESET}")
                # note: Áp dụng hình phạt khi thua trong hầm ngục (mất EXP và Tinh chất).
                lost_essence = self.player['essence'] // 4
                lost_exp = self.player['exp'] // 4
                self.player['essence'] -= lost_essence
                self.player['exp'] -= lost_exp
                slow_print(f"  -> Mất {lost_essence} Tinh chất và {lost_exp} EXP.{RESET}")
                return # Thoát khỏi chế độ hầm ngục
            
            # logic: Thưởng vàng sau khi hoàn thành mỗi tầng.
            floor_gold_reward = floor * 50
            self.player['gold'] = self.player.get('gold', 0) + floor_gold_reward
            slow_print(f"{BRIGHT_YELLOW}[Phần thưởng tầng] Nhận được {floor_gold_reward} Vàng!{RESET}")

        # logic: Nếu người chơi vượt qua tất cả các tầng.
        self._display_boxed_header("CHIẾN THẮNG HẦM NGỤC!", BRIGHT_YELLOW)
        slow_print("Bạn đã vượt qua thử thách và nhận được một phần thưởng huyền thoại!")
        legendary_item = get_random_loot(self.player, min_rarity='legendary')
        self._loot_callback(self.player, None, legendary_item)
class GameConsoleUI:
    def __init__(self, game):
        self.game = game

    def _display_boxed_header(self, title, color=BRIGHT_MAGENTA):
        # note: Hiển thị một tiêu đề được đóng khung, làm cho giao diện người dùng dễ đọc hơn.
        line = "═" * (len(title) + 2)
        print(f"\n{color}╔{line}╗")
        print(f"║ {title} ║")
        print(f"╚{line}╝{RESET}")

    def _show_save_load_menu(self, mode='load'):
        # note: Hiển thị menu cho phép người chơi chọn slot để lưu hoặc tải trò chơi.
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
                    return False # note: Người dùng chọn quay lại menu trước.
                else:
                    slow_print("Lựa chọn không hợp lệ.")
            except ValueError:
                slow_print("Vui lòng nhập một số.")

    def _run_shop_menu(self):
        # note: Hiển thị menu cửa hàng nơi người chơi có thể mua vật phẩm tiêu hao và trang bị ngẫu nhiên, hoặc bán trang bị của mình.
        from utils.display import display_item_info
        from loot.system import CONSUMABLES, SHOP_ITEMS, get_random_loot

        # logic: Chuẩn bị danh sách vật phẩm tiêu hao có sẵn trong cửa hàng với giá cả cố định.
        shop_consumables = [item.copy() for item in CONSUMABLES if item['name'] in SHOP_ITEMS]
        for item in shop_consumables:
            item['price'] = {'common': 25, 'uncommon': 50}.get(item['rarity'], 25)

        # logic: Tạo ra một số lượng vật phẩm trang bị ngẫu nhiên để bán trong cửa hàng, với giá dựa trên độ hiếm.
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

            if main_choice == '1': # note: Lựa chọn mua vật phẩm.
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
                                    # note: Thông báo người chơi nhặt được vật phẩm.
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

            elif main_choice == '2': # note: Lựa chọn bán trang bị.
                while True:
                    inventory = self.game.player.get('inventory', [])
                    if not inventory:
                        slow_print("\nKho đồ của bạn trống trơn!")
                        break

                    print("\n--- Bán Trang bị ---")
                    # logic: Định nghĩa giá trị bán của trang bị dựa trên độ hiếm.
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
                            # note: Thông báo người chơi đã bán thành công vật phẩm.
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
        # note: Hiển thị menu cho phép người chơi phân giải vật phẩm không cần thiết thành vàng, tinh chất và tăng chỉ số độc nhất.
        while True:
            self._display_boxed_header("PHÂN GIẢI VẬT PHẨM", BRIGHT_RED)
            inventory = self.game.player.get('inventory', [])
            if not inventory:
                slow_print("\nKho đồ của bạn trống trơn!")
                input("Nhấn Enter để quay lại...")
                break

            print("\n--- Chọn vật phẩm từ kho để phân giải ---")
            # logic: Định nghĩa giá trị vàng nhận được khi phân giải dựa trên độ hiếm của vật phẩm.
            rarity_value = {'common': (1, 5), 'uncommon': (5, 15), 'rare': (20, 50), 'epic': (80, 150), 'legendary': (200, 400)}
            # logic: Định nghĩa giá trị tinh chất nhận được khi phân giải dựa trên độ hiếm của vật phẩm.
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
                    # logic: Tính toán và áp dụng tăng chỉ số độc nhất của người chơi khi phân giải vật phẩm.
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
        # note: Hướng dẫn người chơi chọn vai trò (archetype) và lớp nhân vật (class) cho nhân vật mới.
        from player.classes import CLASS_ARCHETYPES, PLAYER_CLASSES

        slow_print("Chọn vai trò của bạn:")
        archetypes = list(CLASS_ARCHETYPES.keys())
        # logic: Hiển thị danh sách các vai trò (archetype) có sẵn để người chơi lựa chọn.
        for i, archetype_name in enumerate(archetypes):
            print(f"  {BRIGHT_YELLOW}{i+1}. {archetype_name}{RESET}")

        archetype_choice = -1
        # logic: Vòng lặp chờ người chơi chọn một vai trò hợp lệ.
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
        # logic: Hiển thị danh sách các lớp nhân vật thuộc vai trò đã chọn.
        for i, class_name in enumerate(classes_in_archetype):
            data = PLAYER_CLASSES.get(class_name, {})
            description = data.get('description', 'Một chiến binh bí ẩn.')
            print(f"\n  {BRIGHT_YELLOW}{i+1}. {class_name}{RESET}")
            print(f"     └─ {ITALIC}{description}{RESET}")

        class_choice = -1
        # logic: Vòng lặp chờ người chơi chọn một lớp nhân vật hợp lệ.
        while class_choice < 1 or class_choice > len(classes_in_archetype):
            try:
                raw_choice = input(f"Nhập lựa chọn (1-{len(classes_in_archetype)}): ")
                class_choice = int(raw_choice)
                if class_choice < 1 or class_choice > len(classes_in_archetype):
                    print("Lựa chọn không hợp lệ.")
            except ValueError:
                print("Vui lòng nhập một số.")

        chosen_class = classes_in_archetype[class_choice - 1]
        # logic: Cho phép người chơi nhập tên nhân vật, với tên mặc định là "Người Hồn" nếu không nhập gì.
        player_name = input("Nhập tên nhân vật của bạn: ") or "Người Hồn"
        self.game.player = create_player(chosen_class, player_name)

    def _run_character_menu(self):
        # note: Hiển thị menu quản lý trang bị và kho đồ của người chơi, cho phép trang bị, tháo hoặc phân giải vật phẩm.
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
                # note: Kiểm tra nếu kho đồ trống rỗng.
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
                # note: Kiểm tra nếu người chơi không đang mặc trang bị nào cả.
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
        # note: Vòng lặp chính của trò chơi, xử lý các vòng đấu, lựa chọn của người chơi và hiển thị thông tin.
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
                return # logic: Thoát khỏi vòng lặp chính của trò chơi.
            
            player_decision = 'conquer' if choice == 1 else 'farm'
            
            messages, game_over, win_message = self.game.start_round(player_decision)

            for msg in messages:
                if msg: slow_print(msg)

            if game_over:
                if win_message:
                    sep_line()
                    slow_print(win_message)
                    sep_line()
                break
        
        slow_print(f"\n{self.game.player['name']} kết thúc phiên đấu trường sau {self.game.round_number-1} vòng.")

        def start(self):

            # note: Hiển thị menu chính của trò chơi, cho phép người chơi bắt đầu game mới, tải game hoặc thoát.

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
    if __name__ == "__main__":
        # note: Gán instance của Game cho biến toàn cục để các module khác có thể truy cập.
        game = Game()
        game_instance = game