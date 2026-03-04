"""
Module này quản lý kho đồ và trang bị của người chơi.
"""
from typing import Dict, Any
from utils.display import slow_print, BRIGHT_GREEN, RESET
from player.classes import recalculate_stats

def equip_item(player: Dict[str, Any], item_to_equip: Dict[str, Any]):
    """
    Trang bị một vật phẩm cho người chơi, xử lý việc thay thế vật phẩm cũ.
    """
    slot = item_to_equip.get('slot')
    if not slot:
        slow_print(f"Lỗi: Vật phẩm {item_to_equip['name']} không có vị trí trang bị.")
        return

    # Lấy vật phẩm hiện tại trong slot đó (nếu có)
    current_item = player['equipment'].get(slot)

    # Nếu có vật phẩm cũ, cất nó vào kho đồ
    if current_item:
        player['inventory'].append(current_item)
        slow_print(f"  -> Đã cất {current_item['name']} vào kho đồ.")

    # Trang bị vật phẩm mới
    player['equipment'][slot] = item_to_equip
    slow_print(f"  -> {BRIGHT_GREEN}Đã trang bị: {item_to_equip['name']}{RESET}")

    # Tính toán lại chỉ số của người chơi sau khi thay đổi trang bị
    recalculate_stats(player)
    slow_print("  -> Chỉ số của bạn đã được cập nhật.")

def unequip_item(player: Dict[str, Any], slot_to_unequip: str):
    """
    Tháo một vật phẩm từ một vị trí trang bị và chuyển nó vào kho đồ.
    """
    if slot_to_unequip not in player['equipment'] or player['equipment'][slot_to_unequip] is None:
        slow_print(f"Lỗi: Không có vật phẩm nào ở vị trí {slot_to_unequip}.")
        return

    item_to_unequip = player['equipment'][slot_to_unequip]

    # Chuyển vật phẩm vào kho đồ
    player['inventory'].append(item_to_unequip)
    # Xóa vật phẩm khỏi ô trang bị
    player['equipment'][slot_to_unequip] = None

    slow_print(f"Đã tháo {item_to_unequip['name']} và cất vào kho đồ.")
    recalculate_stats(player)
    slow_print("Chỉ số của bạn đã được cập nhật.")