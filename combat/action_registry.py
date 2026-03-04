# d:\testSomething\combat\action_registry.py

# ACTION_HANDLERS sẽ là từ điển duy nhất chứa tất cả các hàm xử lý hành động.

ACTION_HANDLERS = {}


def register_handler(action_name, handler_func):
    """Hàm để đăng ký một hàm xử lý cho một hành động."""
    if action_name in ACTION_HANDLERS:
        print(f"Cảnh báo: Ghi đè handler cho hành động '{action_name}'")
    ACTION_HANDLERS[action_name] = handler_func

from combat.action_handlers.core import _handle_attack
from combat.action_handlers import generic_skills
from combat.action_handlers import player_actions

# Import các handler cụ thể từ mỗi lớp nhân vật
from combat.action_handlers.player_class import warrior
from combat.action_handlers.player_class import mage
from combat.action_handlers.player_class import assassin
from combat.action_handlers.player_class import archer
from combat.action_handlers.player_class import cleric
from combat.action_handlers.player_class import summoner
from combat.action_handlers.player_class import warlock
from combat.action_handlers.player_class import rune_warrior

# Import các handler của linh thú
from combat.action_handlers import summon

# Import các handler của quái vật
from combat.action_handlers import monster

from combat.action_handlers.generic_combos import (
    _handle_combo_thermal_shock, _handle_combo_lethal_injection, _handle_combo_blind,
    _handle_combo_def_break, _handle_combo_crit_damage_stun, _handle_combo_stun_aoe,
    _handle_combo_holy_burst, _handle_combo_fortress_counter, _handle_combo_soul_imprisonment,
    _handle_combo_runic_overload, _handle_combo_annihilating_arrow_rain,
    _handle_combo_ultimate_sacrifice, _handle_combo_sacred_judgment
)


# Register player-specific actions
register_handler('attack', _handle_attack)
register_handler('Cắn Xé', _handle_attack) # Kỹ năng của pet cũng là đòn đánh thường
register_handler('use_heal_potion', player_actions._handle_action_use_heal_potion)
register_handler('use_mana_potion', player_actions._handle_action_use_mana_potion)
register_handler('exp_boost', player_actions._handle_action_exp_boost)
register_handler('increase_attack', player_actions._handle_action_increase_attack)
register_handler('increase_defense', player_actions._handle_action_increase_defense)
register_handler('stun_enemy', player_actions._handle_action_stun_enemy)
register_handler('flee', player_actions._handle_action_flee)

# Register generic skill handlers
register_handler('Khiên Ánh Sáng', generic_skills._handle_skill_buff)
register_handler('Tăng Cường', generic_skills._handle_skill_buff) # Tên mới
register_handler('Tập Trung', generic_skills._handle_skill_buff) # Sửa lỗi: Đăng ký lại handler cho Tập Trung
register_handler('Nguyền Rủa Chảy Máu', generic_skills._handle_skill_debuff) # Dùng chung handler debuff
register_handler('Bào tử chảy máu', generic_skills._handle_skill_debuff) # Đăng ký tên gốc, giờ dùng cho cả Player và Monster
register_handler('Chạm Ăn Mòn', generic_skills._handle_skill_debuff) # Kỹ năng của quái vật
register_handler('Gầm Thét Khiêu Khích', generic_skills._handle_skill_debuff)
register_handler('Tập Trung Ngắm Bắn', generic_skills._handle_skill_buff)
register_handler('Hồi Phục', cleric._handle_healing_skill)
register_handler('Hút Linh Hồn', generic_skills._handle_skill_debuff) # Đăng ký handler debuff chung
register_handler('Xé Thời Gian', generic_skills._handle_skill_debuff) # Đăng ký handler debuff chung
register_handler('Bạo Kích Linh Hồn', assassin._handle_skill_lien_hoan_kich) # Dùng chung handler gây damage của Sát thủ
register_handler('Thì Thầm Đêm', generic_skills._handle_skill_debuff) # Đăng ký handler debuff chung


# Register class-specific skill handlers
# (Đăng ký theo type để AI dễ nhận diện hơn)
# Warrior
register_handler('Khiên Kích', warrior._handle_skill_shield_bash)
register_handler('Tư Thế Phòng Thủ', warrior._handle_skill_defensive_stance)
register_handler('Khiên Phản Công', warrior._handle_skill_counter_stance)
register_handler('Phản Đòn', warrior._handle_skill_counter_stance)
register_handler('Liều Mạng', warrior._handle_skill_lieu_mang) # Liều Mạng của Chiến binh

# Mage
register_handler('Tụ Năng Lượng', mage._handle_skill_energy_focus)
register_handler('Cầu Lửa', mage._handle_skill_fireball)
register_handler('Băng Giá', mage._handle_skill_frostbolt)
register_handler('Tia Năng Lượng', mage._handle_skill_tia_eldritch) # Dùng chung handler với Tia Eldritch
register_handler('Sấm Sét', mage._handle_skill_tia_eldritch) # Dùng chung handler
register_handler('Bão Phép', mage._handle_skill_bao_phep)
register_handler('Dịch Chuyển Tức Thời', mage._handle_skill_dich_chuyen_tuc_thoi_mage)
register_handler('Tia Eldritch', mage._handle_skill_tia_eldritch)
register_handler('Biển Lửa', mage._handle_skill_bien_lua)
register_handler('Bão Băng', mage._handle_skill_frostbolt) # Uses the same handler as Băng Giá
register_handler('Eldritch Cơn Thịnh Nộ', mage._handle_skill_eldritch_fury) # Đăng ký kỹ năng mới
# Assassin
register_handler('Liên Hoàn Kích', assassin._handle_skill_lien_hoan_kich)
register_handler('Kết Liễu', assassin._handle_skill_ket_lieu)
register_handler('Ẩn Thân', assassin._handle_skill_an_than)
register_handler('Bóng Ma Hút Máu', assassin._handle_skill_bong_ma_hut_mau)
register_handler('Dịch Chuyển Sát Na', assassin._handle_skill_dich_chuyen_sat_na)
register_handler('Đoạt Mệnh', assassin._handle_skill_doat_menh)
register_handler('Ám Sát', assassin._handle_skill_am_sat)
register_handler('Tốc Chiến', rune_warrior._handle_skill_toc_chien) # Handler này giờ đã đủ thông minh để xử lý nhiều lớp nhân vật
register_handler('Phi Tiêu Độc', generic_skills._handle_skill_debuff) # Dùng chung handler debuff
register_handler('Đâm Xuyên Phá', assassin._handle_skill_lien_hoan_kich) # Dùng chung handler

# Archer
register_handler('Tên Xuyên Phá', archer._handle_skill_piercing_shot) # Đăng ký handler mới
register_handler('Mưa Tên', archer._handle_skill_arrow_rain) # Đăng ký handler mới
register_handler('Mũi Tên Đánh Dấu', archer._handle_skill_marked_shot) # Đăng ký handler mới
register_handler('Mũi Tên Gió', archer._handle_skill_wind_arrow) # Dùng handler riêng
register_handler('Gió Lốc', mage._handle_skill_frostbolt) # Dùng chung handler với Băng Giá
# Cleric
register_handler('Chữa Lành', cleric._handle_healing_skill)
register_handler('Heal', summoner._handle_summoner_healing) # Đăng ký handler hồi máu của Triệu hồi sư với type 'Heal'
register_handler('Can Thiệp Thánh Thần', cleric._handle_skill_can_thiep_thanh_than)
register_handler('Thánh Quang Dẫn Lối', cleric._handle_skill_thanh_quang_dan_loi)
register_handler('Ban Phước', cleric._handle_skill_ban_phuoc)
register_handler('Thánh Quang Trừng Phạt', cleric._handle_skill_thanh_quang_trung_phat)
register_handler('Thánh Phạt Hồi Sinh', cleric._handle_skill_thanh_phat_hoi_sinh)
register_handler('Trừng Phạt', cleric._handle_skill_trung_phat)
register_handler('Thánh Quang Phán Xét', cleric._handle_skill_anh_sang_phan_xet) # Dùng chung handler
register_handler('Trừng Phạt Cao Cấp', cleric._handle_skill_trung_phat_cao_cap)
register_handler('Ánh Sáng Trừng Phạt', cleric._handle_skill_anh_sang_trung_phat)
register_handler('Ánh Sáng Phán Xét', cleric._handle_skill_anh_sang_phan_xet)
# Summoner
register_handler('Roi Linh Hồn', summoner._handle_skill_roi_linh_hon)
register_handler('Linh Thú Cuồng Nộ', summoner._handle_skill_linh_thu_cuong_no)
register_handler('Liên Kết Sự Sống', summoner._handle_summoner_healing)
register_handler('Chỉ Huy Linh Thú', summoner._handle_skill_chi_huy_linh_thu)
register_handler('Triệu Hồi Linh Thú', summon._handle_skill_trieu_hoi_linh_thu)
register_handler('Hiến Tế Sức Mạnh', summoner._handle_skill_hien_te_suc_manh)
register_handler('Linh Thú Cường Hóa', summoner._handle_skill_linh_thu_cuong_hoa)
register_handler('Hồi Sinh Linh Thú', summoner._handle_skill_hoi_sinh_linh_thu)
register_handler('Triệu Hồi Golem', summoner._handle_skill_trieu_hoi_golem)
# Warlock
register_handler('Lời Nguyền Suy Yếu', warlock._handle_skill_loi_nguyen_suy_yeu)
register_handler('Bùng Nổ Nguyền Rủa', warlock._handle_skill_bung_no_nguyen_rua)
register_handler('Hấp Thụ Sinh Lực', warlock._handle_skill_hap_thu_sinh_luc)
register_handler('Hủy Diệt Linh Hồn', warlock._handle_skill_bung_no_nguyen_rua) # Tạm dùng handler bùng nổ
register_handler('Gặt Hồn', warlock._handle_skill_gat_hon)
register_handler('Nguyền Rủa Phân Rã', warlock._handle_skill_nguyen_rua_phan_ra)
register_handler('Tia Năng Lượng Hắc Ám', warlock._handle_skill_dark_energy_beam) # Đăng ký handler mới
register_handler('Kích Nổ Suy Yếu', warlock._handle_skill_kich_no_suy_yeu) # Đăng ký handler mới
register_handler('Ám Ảnh Hư Không', generic_skills._handle_skill_debuff) # Dùng chung handler debuff
register_handler('Hơi Thở Rồng', mage._handle_skill_bao_phep) # Tạm dùng handler AoE của Mage

# Bloodline Skills
register_handler('Lôi Thần Kích', mage._handle_skill_tia_eldritch) # Dùng chung handler
register_handler('Mắt Ưng Huyết Lệ', generic_skills._handle_skill_debuff) # Dùng chung handler debuff
register_handler('Hồi Sinh Vĩnh Cửu', None) # Passive, không cần handler thực thi
register_handler('Máu Thù Hận', None) # Passive, không cần handler thực thi
register_handler('Dòng Chảy Bí Ẩn', None) # Passive, không cần handler thực thi
register_handler('Giao Ước Bất Diệt', None) # Passive, không cần handler thực thi
register_handler('Cổ Ngữ Huyết Thệ', None) # Passive, không cần handler thực thi
register_handler('Bản Năng Sinh Tồn', None) # Passive, không cần handler thực thi
register_handler('Tái Sinh', None) # Passive, không cần handler thực thi

# Rune Warrior
register_handler('Cổ Ngữ Hấp Thụ', rune_warrior._handle_skill_co_ngu_hap_thu)
register_handler('Giải Phóng Cổ Ngữ', rune_warrior._handle_skill_giai_phong_co_ngu)
register_handler('Cường Hóa Cổ Ngữ', rune_warrior._handle_skill_cuong_hoa_co_ngu)
register_handler('Cổ Ngữ Hộ Thể', rune_warrior._handle_skill_co_ngu_ho_the) # Dùng handler riêng
register_handler('Bùng Nổ Cổ Ngữ', rune_warrior._handle_skill_bung_no_co_ngu)

# Register combo handlers
register_handler('thermal_shock', _handle_combo_thermal_shock)
register_handler('lethal_injection', _handle_combo_lethal_injection)
register_handler('blind', _handle_combo_blind)
register_handler('def_break', _handle_combo_def_break)
register_handler('crit_damage_stun', _handle_combo_crit_damage_stun)
register_handler('stun_aoe', _handle_combo_stun_aoe)
register_handler('holy_burst', _handle_combo_holy_burst)
register_handler('fortress_counter', _handle_combo_fortress_counter)
register_handler('soul_imprisonment', _handle_combo_soul_imprisonment)
register_handler('runic_overload', _handle_combo_runic_overload)
register_handler('annihilating_arrow_rain', _handle_combo_annihilating_arrow_rain)
register_handler('ultimate_sacrifice', _handle_combo_ultimate_sacrifice)
register_handler('sacred_judgment', _handle_combo_sacred_judgment)


# Register summon skill handlers
register_handler('Khiên Năng Lượng', summon._handle_skill_khieng_nang_luong)
register_handler('Né Tránh Hoàn Hảo', summon._handle_skill_ne_tranh_hoan_hao)
register_handler('Tấn Công Phép Thuật', summon._handle_skill_tan_cong_phep_thuat)
register_handler('Mổ', summon._handle_skill_mo) # Đăng ký handler mới cho Mổ
register_handler('Triệu Hồi Ảo Ảnh', summon._handle_skill_trieu_hoi_ao_anh)

# Register monster skill handlers
# Lưu ý: Tên kỹ năng của quái vật được tạo động, việc đăng ký có thể cần một cơ chế linh hoạt hơn.
# Đăng ký handler cho tên kỹ năng gốc của Boss
register_handler('Tự Cường Hóa', generic_skills._handle_skill_buff) # Boss
register_handler('Gọi Đệ Tử', monster._handle_skill_summon_minion) # Boss
register_handler('Hút Năng Lượng', generic_skills._handle_skill_debuff) # Boss
register_handler('Vụ Nổ Năng Lượng', generic_skills._handle_skill_debuff) # Boss
register_handler('Trường Phá Vỡ', generic_skills._handle_skill_debuff) # Boss
register_handler('Lời Nguyền Tận Thế', generic_skills._handle_skill_debuff) # Boss
register_handler('Triệu Hồi Tinh Anh', monster._handle_skill_summon_minion) # Boss
register_handler('summon_minion', monster._handle_skill_summon_minion)
register_handler('minion_attack', monster._handle_minion_attack)

def get_handler(action_name):
    """Lấy hàm xử lý cho một hành động."""
    return ACTION_HANDLERS.get(action_name)