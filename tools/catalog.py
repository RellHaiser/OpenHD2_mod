"""catalog.py [ROOT] : write docs/Combat_Catalog.md from the item tables and models in mods/.

Reads mods/Tables_All/items.sav (tools/make_tables.py), the original game's table with our items. Names come from mods/Weapon_Names, then from a local English TEXTY.txt
of the game if one is found. Pictures are those that tools/catalog_render.py wrote.
ROOT is the repository.
"""
import os
import re
import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE.parent
MODS = ROOT / "mods"
DOCS = ROOT / "docs"
CATALOG = DOCS / "catalog"

SLOT_FULL, SLOT_EMPTY, MAX_SLOTS = 508, 4, 500
SUB_SIZE = {0: 0x24, 1: 0x28, 2: 0x88, 3: 0x80, 4: 0x10, 5: 0x0C, 6: 0x0C, 7: 0x1C, 8: 0x10, 9: 0x00}
KIND_DWORDS = {0: 1, 1: 4, 2: 5}
CD = 0xCDCDCDCD

# Combat items of Hidden & Dangerous 2 and Sabre Squadron.
ORIGINAL = {
    0, 1, 2, 3, 4, 5, 6, 7, 8, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26,
    28, 29, 30, 31, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42, 43, 45, 46, 47, 48, 49, 50, 51, 52, 55,
    56, 57, 60, 61, 62, 63, 66, 67, 68, 70, 71,
    259, 260, 261, 262, 263, 264, 251,
}
OURS = {
    309, 361, 362, 363, 364, 365, 366, 367, 368, 369,
    405, 406, 407, 409, 410, 411, 413, 415, 421, 423, 424, 425, 426, 427,
    430, 431, 432, 433, 435, 436, 438, 440, 442, 444, 445, 447, 448, 450, 452, 453, 454, 458, 460, 461, 462,
}

# Group, country. Faction comes from the table's team, with a note where the gun is mounted.
META = {
    0: ("pistols", "Germany"), 1: ("pistols", "United Kingdom"), 2: ("pistols", "United States"),
    3: ("pistols", "Japan"), 5: ("pistols", "Soviet Union"), 260: ("pistols", "Germany"),
    261: ("pistols", "United Kingdom"),
    411: ("pistols", "Italy"), 413: ("pistols", "Germany"), 415: ("pistols", "Belgium"),
    421: ("pistols", "France"),
    4: ("rifles", "Germany"), 6: ("rifles", "United Kingdom"), 7: ("rifles", "United Kingdom"),
    8: ("rifles", "Soviet Union"), 10: ("rifles", "United States"), 11: ("rifles", "United States"),
    12: ("rifles", "Japan"), 13: ("rifles", "Germany"), 14: ("rifles", "United States"),
    15: ("rifles", "United States"), 16: ("rifles", "Japan"), 17: ("rifles", "United Kingdom"),
    26: ("rifles", "Germany"), 262: ("rifles", "Germany"), 263: ("rifles", "France"),
    405: ("rifles", "United Kingdom"), 407: ("rifles", "United States"), 409: ("rifles", "United States"),
    426: ("rifles", "Soviet Union"), 433: ("rifles", "Italy"), 435: ("rifles", "Italy"), 447: ("rifles", "Italy"), 448: ("rifles", "Soviet Union"),
    458: ("rifles", "United Kingdom"), 460: ("rifles", "United States"), 461: ("rifles", "United States"),
    18: ("smg", "Germany"), 20: ("smg", "United States"), 21: ("smg", "United Kingdom"),
    22: ("smg", "United Kingdom"), 24: ("smg", "Soviet Union"), 25: ("smg", "Soviet Union"),
    406: ("smg", "United Kingdom"), 423: ("smg", "United Kingdom"), 425: ("smg", "Japan"),
    436: ("smg", "Italy"), 442: ("smg", "France"), 450: ("smg", "United States"), 462: ("smg", "United States"),
    19: ("mg", "Czechoslovakia"), 28: ("mg", "United States"), 29: ("mg", "United Kingdom"),
    31: ("mg", "Soviet Union"), 309: ("mg", "Germany"), 362: ("mg", "Germany"),
    424: ("mg", "United Kingdom"), 427: ("mg", "Japan"), 438: ("mg", "Italy"), 440: ("mg", "France"),
    23: ("shotgun", "Germany"),
    38: ("at", "Germany"), 39: ("at", "United States"), 264: ("at", "Germany"),
    60: ("grenades", "United Kingdom"), 61: ("grenades", "Germany"), 62: ("grenades", "United Kingdom"),
    63: ("grenades", "Japan"), 410: ("grenades", "Italy"), 430: ("grenades", "United States"),
    431: ("grenades", "Soviet Union"), 452: ("grenades", "France"), 453: ("grenades", "Soviet Union"), 454: ("grenades", "Soviet Union"), 432: ("grenades", "Germany"), 444: ("grenades", "United Kingdom"),
    66: ("mines", "United Kingdom"), 67: ("mines", "United Kingdom"), 68: ("mines", "United Kingdom"),
    70: ("mines", "Germany"), 71: ("mines", "Germany"), 251: ("mines", "United Kingdom"), 445: ("mines", "Germany"),
    56: ("knives", "Germany"), 57: ("knives", "United Kingdom"),
    30: ("mounted", "Japan"), 33: ("mounted", "Germany"), 34: ("mounted", "United States"),
    35: ("mounted", "United States"), 36: ("mounted", "United States"), 37: ("mounted", "Germany"),
    40: ("mounted", "Czechoslovakia"), 41: ("mounted", "Germany"), 42: ("mounted", "Germany"),
    43: ("mounted", "Germany"), 45: ("mounted", "Germany"), 46: ("mounted", "Germany"),
    47: ("mounted", "Germany"), 49: ("mounted", "Germany"), 51: ("mounted", "Germany"), 55: ("mounted", "Germany"),
    259: ("mounted", "Germany"), 361: ("mounted", "Germany"), 369: ("mounted", "Germany"), 363: ("mounted", "Italy"),
}

# Carried model, first-person model. Absent: text only.
CARRIED = {
    0: ("w_para", "w_paraFPV"), 1: ("w_enfield", "w_enfieldFPV"), 2: ("w_colt", "w_coltFPV"),
    3: ("w_taisho", "w_taishoFPV"), 5: ("w_tokarev", "w_tokarevFPV"),
    260: ("w_parasil", "w_parasil_fpv"), 261: ("w_flare", "w_flaregunfpv"),
    411: ("w_b34", "w_b34FPV"), 413: ("w_p38", "w_p38FPV"), 415: ("w_hp35", "w_hp35FPV"),
    421: ("w_m35a", "w_m35aFPV"),
    4: ("w_98k", "w_98KFPV"), 6: ("w_lee", "w_LeeFPV"), 7: ("w_delisle", "w_delisFPV"),
    8: ("w_mosnag", "w_mosnagfpv"), 10: ("w_garand", "w_garandfpv"), 11: ("w_m1carab", "w_m1carabFPV"),
    12: ("w_arisaka", "w_arisFPV"), 13: ("w_98ks", "w_98ksFPV"), 14: ("w_spring", "w_springFPV"),
    15: ("w_springo", "w_springoFPV"), 16: ("w_s_arisaka", "w_s_arisFPV"), 17: ("w_lees", "w_LeesFPV"),
    26: ("w_44mp", "w_44mpFPV"), 262: ("w_g43", "w_g43fpv"), 263: ("w_MAS", "w_masfpv"),
    405: ("w_no5", "w_no5fpv"), 407: ("w_m2car", "w_m2carfpv"), 409: ("w_m1a1", "w_m1a1fpv"),
    426: ("w_mospu", "w_mospuFPV"), 433: ("w_carcano", "w_carcanofpv"), 435: ("w_car91s", "w_car91sfpv"), 447: ("w_car91", "w_car91fpv"), 448: ("w_svt40", "w_svt40fpv"),
    458: ("w_smle", "w_smlefpv"), 460: ("w_spr03a3", "w_spr03a3FPV"), 461: ("w_spr03a4", "w_spr03a4FPV"),
    18: ("w_40mp", "w_40mpfpv"), 20: ("w_thom", "w_thomFPV"), 21: ("w_sten", "w_stenfpv"),
    22: ("w_stensil", "w_s_stenFPV"), 24: ("w_spagin", "w_spaginFPV"), 25: ("w_ppsh", "w_PPShFPV"),
    406: ("w_stenmk5", "w_stenmk5fpv"), 423: ("w_stenmk6s", "w_stenmk6sfpv"),
    425: ("w_type100", "w_type100fpv"), 436: ("w_beretta38", "w_beretta38fpv"),
    442: ("w_mas38", "w_mas38fpv"), 450: ("w_m3", "w_m3fpv"), 462: ("w_thom28", "w_thom28fpv"),
    19: ("w_26ZB", "w_26ZBfpv"), 28: ("w_Bar", "w_barFPV"), 29: ("w_bren", "w_brenFPV"),
    31: ("w_deg", "w_degFPV"), 309: ("w_mg34", "w_mg34FPV"), 362: ("w_mg42", "w_mg42FPV"),
    424: ("w_bren3", "w_bren3fpv"), 427: ("w_type99", "w_type99fpv"),
    438: ("w_breda30", "w_breda30FPV"), 440: ("w_fm2429", "w_fm2429fpv"),
    23: ("w_sidebyside", "w_sidebysideFPV"),
    38: ("w_panzer", "w_panzerFPV"), 39: ("w_bazooka", "w_bazookFPV"), 264: ("w_panschr", "w_pschrek_fpv"),
    60: ("w_No69", "w_No69FPV"), 61: ("w_sthndgr", "w_sthndgrFPV"), 62: ("w_No36b", "w_No36bFPV"),
    63: ("w_97type", "w_97typeFPV"), 410: ("w_srcm35", "w_srcm35fpv"), 430: ("w_m1gran", "w_m1granfpv"),
    431: ("w_f1gran", "w_f1granfpv"), 452: ("w_f1fr", "w_f1frfpv"), 453: ("w_rgd33", "w_rgd33fpv"), 454: ("w_rgd33j", "w_rgd33jfpv"), 432: ("w_m39egg", "w_m39eggfpv"), 444: ("w_gammon82", "w_gammon82FPV"),
    66: ("w_charge", "w_chargeFPV"), 67: ("d_explbag", "d_explbagFPV"), 68: ("w_dynamite", "w_dynamitefpv"),
    70: ("w_antiman", "w_antimanfpv"), 71: ("w_antitank", "w_antitankfpv"),
    251: ("d_magmine", "d_magmineFPV"), 445: ("w_hafthohl", "w_hafthohlFPV"),
    56: ("w_gerknife", "w_gerknifeFPV"), 57: ("w_cknife", "w_cknifefpv"),
}

# Placed guns: one row per model this repository ships, otherwise one text row.
MOUNTED_MODELS = {
    30: [("w_97Stand", "Type 92, bunker"), ("w_97Crouch", "Type 92, tripod")],
    33: [("w_mg42Crouch", "MG 42, Lafette"), ("w_mg42Stand", "MG 42, bipod standing"),
         ("w_mg42Lie", "MG 42, bipod lying"), ("w_mg42MP", "MG 42, anti-aircraft tripod")],
    34: [("w_1919Crouch", "M1919A4, tripod crouching"), ("w_1919Stand", "M1919A4, tripod standing"),
         ("w_1919Lie", "M1919A4, tripod lying")],
    35: [("la_BoatGun", "Twin .50, Mark 17")],
    36: [("w_M2Crouch", "M2HB, tripod crouching"), ("w_M2Stand", "M2HB, tripod standing"),
         ("w_M2Lie", "M2HB, tripod lying")],
    41: [("la_kan17mm", "leFH 18/40, green"), ("la_kan17mmW", "leFH 18/40, snow")],
    46: [("la_flak", "Flak 38, sand"), ("la_flakE", "Flak 38, grey"), ("la_flakW", "Flak 38, snow")],
    47: [("la_flak4x38", "Flakvierling 38, grey socket"), ("la_flak4x38D", "Flakvierling 38, sand"),
         ("la_flak4x38E", "Flakvierling 38, grey"), ("la_flak4x38W", "Flakvierling 38, snow")],
    40: [("la_m_Bunkr01", "TK vz. 37, telescope"), ("la_m_Bunkr02", "TK vz. 37, iron sights")],
    49: [("la_flak88D", "8.8 cm Flak 36, sand"), ("la_flak88E", "8.8 cm Flak 36, grey"),
         ("la_flak88W", "8.8 cm Flak 36, snow")],
    51: [("la_Pancer_Vez", "Panzer III turret, burnt out")],
    259: [("la_Pak40", "PaK 40")],
    361: [("w_mg34Crouch", "MG 34, Lafette"), ("w_mg34Stand", "MG 34, bipod standing"),
          ("w_mg34MP", "MG 34, anti-aircraft tripod")],
    369: [("w_mg34Lie", "MG 34, bipod lying, drum")],
    363: [("w_BredaCrouch", "Breda M37, tripod crouching"), ("w_BredaStand", "Breda M37, mast"),
          ("w_BredaLie", "Breda M37, tripod lying")],
}

# Driveable vehicles. original True = in the game; model only when mods/ has it.
VEHICLES = [
    ("la_jeepuvj", "US Jeep", True, "Allies", "United States", "la_jeepuvj"),
    ("la_jeepW", "US Jeep, winter", True, "Allies", "United States", "la_JeepW"),
    ("la_jeepK", "US Jeep, hood up", True, "Allies", "United States", "la_JeepK"),
    ("la_Jeepsas", "SAS Jeep, M1919A4", True, "Allies", "United Kingdom", "la_Jeepsas"),
    ("la_jeepM2H", "US Jeep, M2HB", False, "Allies", "United States", "la_jeepM2H"),
    ("la_JeepsM2", "SAS Jeep, M1919A4 and M2HB", False, "Allies", "United Kingdom", "la_JeepsM2"),
    ("la_citroen", "Citroën 11", True, "Both", "France", "la_citroen"),
    ("la_kubelAf", "Kübelwagen, Africa", True, "Axis", "Germany", "la_kubelAf"),
    ("la_kubelAfbez", "Kübelwagen, Africa, open", True, "Axis", "Germany", "la_kubelAfbez"),
    ("la_kubelEv", "Kübelwagen, Europe", True, "Axis", "Germany", "la_kubelEv"),
    ("la_kubelEvbez", "Kübelwagen, Europe, open", True, "Axis", "Germany", "la_kubelEvbez"),
    ("la_kubelW", "Kübelwagen, winter", True, "Axis", "Germany", "la_kubelW"),
    ("la_Kubel_rus", "Kübelwagen, Red Army, open", True, "Allies", "Soviet Union", "la_Kubel_rus"),
    ("la_BmwR75", "BMW R75", True, "Axis", "Germany", "la_BmwR75"),
    ("la_BmwR75M", "BMW R75, MG 34", False, "Axis", "Germany", "la_BmwR75M"),
    ("la_BmwR75Af", "BMW R75, Africa", False, "Axis", "Germany", "la_BmwR75Af"),
    ("la_BmwR75MAf", "BMW R75, Africa, MG 34", False, "Axis", "Germany", "la_BmwR75MAf"),
    ("la_Trialce", "Moto Guzzi Trialce", False, "Axis", "Italy", "la_Trialce"),
    ("la_Bedford", "Bedford OYD", True, "Allies", "United Kingdom", "la_Bedford"),
    ("la_halftruck", "M3 half-track", True, "Allies", "United States", "la_halftruck"),
    ("la_krupp", "Krupp Protze", True, "Axis", "Germany", "la_krupp"),
    ("la_tatra_c", "Tatra 57 A", True, "Axis", "Czechoslovakia", "la_tatra_c"),
    ("la_OpelE", "Opel Blitz, Europe", True, "Axis", "Germany", "La_OpelE"),
    ("la_OpelAfK", "Opel Blitz, Africa", True, "Axis", "Germany", "la_OpelAfK"),
    ("la_opelAfK_duo", "Opel Blitz, Africa, Sabre Squadron", True, "Axis", "Germany", "la_opelAfK_duo"),
    ("la_OpelAf", "Opel Blitz, Africa, open", True, "Axis", "Germany", "La_OpelAf"),
    ("la_OpelWin", "Opel Blitz, winter", True, "Axis", "Germany", "La_OpelWin"),
    ("la_OpelWDuo", "Opel Blitz, winter, Sabre Squadron", True, "Axis", "Germany", "La_OpelWDuo"),
    ("la_OpelFAf", "Opel Blitz, Africa, with Flak", True, "Axis", "Germany", "la_OpelFAf"),
    ("la_MercL3000", "Mercedes-Benz L 3000", False, "Axis", "Germany", "la_MercL3000"),
    ("la_Spa38Breda", "FIAT-SPA 38R with the 20 mm Breda 20/65", False, "Axis", "Italy", "la_Spa38Breda"),
    ("la_OpelAdmir", "Opel Admiral", False, "Axis", "Germany", "la_OpelAdmir"),
    ("la_hakl_Af", "Sd.Kfz. 251, Africa", True, "Axis", "Germany", "la_hakl_Af"),
    ("la_hakl_Ev", "Sd.Kfz. 251, Europe", True, "Axis", "Germany", "la_hakl_Ev"),
    ("la_puma", "Sd.Kfz. 234 Puma", True, "Axis", "Germany", "la_puma"),
    ("la_kfz222", "Sd.Kfz. 222, Europe", False, "Axis", "Germany", "la_kfz222"),
    ("la_kfz222af", "Sd.Kfz. 222, Africa", False, "Axis", "Germany", "la_kfz222af"),
    ("la_kfz222gr", "Sd.Kfz. 222, grey", False, "Axis", "Germany", "la_kfz222gr"),
    ("la_sherman", "Sherman", True, "Allies", "United States", "la_sherman"),
    ("la_shermanAf", "Sherman, Africa", True, "Allies", "United States", "la_shermanAf"),
    ("la_shermanW", "Sherman, winter", True, "Allies", "United States", "la_shermanW"),
    ("la_Panzer III", "Panzer III Ausf. E, Europe", True, "Axis", "Germany", "la_Panzer III"),
    ("la_Panzer IIIAf", "Panzer III Ausf. E, Africa", True, "Axis", "Germany", "la_Panzer IIIAf"),
    ("la_Panzer IIIW", "Panzer III Ausf. E, winter", False, "Axis", "Germany", "la_Panzer IIIW"),
    ("la_Panzer3J_E", "Panzer III Ausf. J, Europe", False, "Axis", "Germany", "la_Panzer3J_E"),
    ("la_Panzer3J_A", "Panzer III Ausf. J, Africa", False, "Axis", "Germany", "la_Panzer3J_A"),
    ("la_Panzer3J_W", "Panzer III Ausf. J, winter", False, "Axis", "Germany", "la_Panzer3J_W"),
    ("la_Panzer4F2", "Panzer IV Ausf. F2", False, "Axis", "Germany", "la_Panzer4F2"),
    ("la_Panzer4G_E", "Panzer IV Ausf. G, Europe", False, "Axis", "Germany", "la_Panzer4G_E"),
    ("la_Panzer4G_A", "Panzer IV Ausf. G, Africa", False, "Axis", "Germany", "la_Panzer4G_A"),
    ("la_Panzer4G_W", "Panzer IV Ausf. G, winter", False, "Axis", "Germany", "la_Panzer4G_W"),
    ("la_Panzer4G_S", "Panzer IV Ausf. G, late", False, "Axis", "Germany", "la_Panzer4G_S"),
    ("la_StugIIIG_E", "StuG III Ausf. G, grey", False, "Axis", "Germany", "la_StugIIIG_E"),
    ("la_StugIIIG_W", "StuG III Ausf. G, winter", False, "Axis", "Germany", "la_StugIIIG_W"),
    ("la_StugIIIG_S", "StuG III Ausf. G, side skirts", False, "Axis", "Germany", "la_StugIIIG_S"),
    ("la_panther", "Panther Ausf. A", True, "Axis", "Germany", "la_panther"),
    ("la_PantherG_W", "Panther Ausf. G, winter", False, "Axis", "Germany", "la_PantherG_W"),
    ("la_tiger", "Tiger I, Africa", True, "Axis", "Germany", "La_tiger"),
    ("la_tigerEv", "Tiger I, Europe", True, "Axis", "Germany", "La_tigerEv"),
    ("la_tigerW", "Tiger I, winter", True, "Axis", "Germany", "la_tigerW"),
    ("la_M13_40", "M13/40", False, "Axis", "Italy", "la_M13_40"),
    ("la_Isu152", "ISU-152", True, "Allies", "Soviet Union", "la_Isu152"),
    ("la_PTBoat", "PT boat", True, "Allies", "United States", None),
    ("la_PT_boat", "PT boat", True, "Allies", "United States", None),
    ("la_minipon", "Chariot Mk I, mini-submarine", True, "Allies", "United Kingdom", "la_minipon"),
    ("la_Ju52", "Junkers Ju 52", True, "Axis", "Germany", None),
    ("la_Ju52Af", "Junkers Ju 52, Africa", True, "Axis", "Germany", None),
    ("la_Ju88", "Junkers Ju 88", True, "Axis", "Germany", None),
    ("la_ju87", "Junkers Ju 87", True, "Axis", "Germany", None),
    ("la_Bf109Let", "Messerschmitt Bf 109", True, "Axis", "Germany", "la_Bf109Let"),
    ("la_ma200_let", "Macchi C.200", True, "Axis", "Italy", "la_ma200_let"),
    ("la_Bf 110", "Messerschmitt Bf 110", True, "Axis", "Germany", None),
    ("la_spitfire", "Supermarine Spitfire", True, "Allies", "United Kingdom", None),
    ("la_spitfireE", "Supermarine Spitfire", True, "Allies", "United Kingdom", None),
]

# Weapons cut from the game: name, faction, country, ammunition item or None, what is left of them.
# The ammunition is that of the game's own items.sav: mods/Tables_All has the KwK shells of this repository in 207 and 208.
CUT = [
    ("Flamethrower, Portable, No.2", "Allies", "United Kingdom", 208,
     "An icon of the weapon; the ammunition `AMMO Flamethrow` in `items.sav`, with the icon `ii_br-flmthr2-m`"),
    ("Flammenwerfer 35", "Axis", "Germany", 207,
     "An icon of the weapon; the ammunition `AMMO Flammewer` in `items.sav`, with the icon `ii_ge-flmwr35-m`"),
    ("FG 42", "Axis", "Germany", 196,
     "A reference in `TEXTY.txt`; the ammunition `AMMO FG 42` in `items.sav`, 20 rounds, with the icon `ii_ge-fg42-m`"),
    ("Sawed-off shotgun", "—", "—", None, "An icon of the weapon"),
]

GROUPS = [
    ("pistols", "Pistols"), ("rifles", "Rifles"), ("smg", "Submachine guns"),
    ("mg", "Machine guns"), ("shotgun", "Shotgun"), ("at", "Anti-tank"),
    ("grenades", "Grenades"), ("mines", "Mines and charges"), ("knives", "Knives"),
    ("mounted", "Mounted guns"), ("vehicles", "Vehicles"),
]

NAME_FALLBACK = {
    35: "Browning .50 Twin", 41: "10.5 cm leFH 18/40", 45: "Flak 38, placeholder (`Flak TMP`)",
    # The table calls them MG 15_2, MG 15_1, MG 81_2 and MG 81_1. All four are the guns of the Ju 88 in Africa6.
    37: "MG 81, Junkers Ju 88 (Africa6)", 42: "MG 81, Junkers Ju 88 (Africa6)",
    43: "MG 81, Junkers Ju 88 (Africa6)", 55: "MG 81, Junkers Ju 88 (Africa6)",
    66: "Clam Mk III", 67: "Explosives bag", 68: "Dynamite", 251: "Limpet mine",
    260: "Parabellum P08, silenced", 261: "Webley signal pistol",
    264: "Panzerschreck", 309: "MG 34", 361: "MG 34", 369: "MG 34", 362: "MG 42", 363: "Breda M37",
}
AXIS = {"Germany", "Japan", "Italy", "Czechoslovakia"}
ALLIES = {"United States", "United Kingdom", "Soviet Union", "France", "Belgium"}


def cstr(b):
    return b.split(b"\0", 1)[0].decode("latin-1")


def parse_items(data):
    out, p = {}, 0
    while len(out) < MAX_SLOTS and p + 4 <= len(data):
        flag = struct.unpack_from("<I", data, p)[0]
        slot = len(out)
        if flag == 0:
            p += SLOT_EMPTY
            out[slot] = None
            continue
        if flag == CD:
            break
        rec = data[p:p + SLOT_FULL]
        if len(rec) < SLOT_FULL:
            break
        kind = struct.unpack_from("<I", rec, 4)[0]
        if kind not in KIND_DWORDS:
            break
        sel1 = struct.unpack_from("<I", rec, 0x88)[0]
        cls1 = sel1 - 1 if sel1 else None
        n1 = SUB_SIZE[cls1] if cls1 in SUB_SIZE else 0
        sub1 = rec[0x8C:0x8C + n1]
        o2 = 0x8C + n1
        sel2 = struct.unpack_from("<I", rec, o2)[0]
        cls2 = sel2 - 1 if sel2 else None
        n2 = SUB_SIZE[cls2] if cls2 in SUB_SIZE else 0
        ko = 8 + 0xA8 + n1 + n2
        kv = struct.unpack_from("<%di" % KIND_DWORDS[kind], rec, ko)
        out[slot] = {
            "kind": kind, "fpv": cstr(rec[8:0x1C]), "model": cstr(rec[0x30:0x44]),
            "name": cstr(rec[0x58:0x6C]), "text": struct.unpack_from("<i", rec, 0x6C)[0],
            "weight": struct.unpack_from("<f", rec, 0x70)[0],
            "team": struct.unpack_from("<i", rec, 0x84)[0],
            "cls1": cls1, "sub1": sub1, "vals": kv,
        }
        p += SLOT_FULL
    return out


def merge_tables():
    # The original game's table with every item of ours: tools/make_tables.py builds it.
    return {slot: item for slot, item in parse_items((MODS / "Tables_All" / "items.sav").read_bytes()).items() if item}


def load_texts():
    texts = {}
    candidates = [
        Path(os.environ["HD2_TEXT"]) if os.environ.get("HD2_TEXT") else None,
        ROOT.parent.parent.parent.parent / "HD2_SabreSquadron" / "references" / "original_game" / "HD2_ENG_GOG" / "Text" / "english" / "TEXTY.txt",
        ROOT.parent / "HD2_SabreSquadron" / "references" / "original_game" / "HD2_ENG_GOG" / "Text" / "english" / "TEXTY.txt",
        ROOT / "unpacked" / "Text" / "english" / "TEXTY.txt",
    ]
    for path in candidates:
        if path and path.is_file():
            for line in path.read_text(encoding="latin-1", errors="replace").splitlines():
                m = re.match(r'\s*(\d+)\s+"([^"]*)"', line)
                if m:
                    texts[int(m.group(1))] = m.group(2).strip()
            break
    names = MODS / "Weapon_Names" / "Text" / "english" / "OPENHD2_WEAPONS.txt"
    if names.is_file():
        for line in names.read_text(encoding="utf-8", errors="replace").splitlines():
            m = re.match(r'\s*(\d+)\s+"([^"]*)"', line)
            if m:
                texts[int(m.group(1))] = m.group(2).strip()
    extra = MODS / "PT_Boat_Gun" / "Text"
    if extra.is_dir():
        for path in extra.rglob("*.txt"):
            for line in path.read_text(encoding="latin-1", errors="replace").splitlines():
                m = re.match(r'\s*(\d+)\s+"([^"]*)"', line)
                if m:
                    texts[int(m.group(1))] = m.group(2).strip()
    return texts


def f32(buf, off):
    if off + 4 > len(buf):
        return None
    return struct.unpack_from("<f", buf, off)[0]


def i32(buf, off):
    if off + 4 > len(buf):
        return None
    return struct.unpack_from("<i", buf, off)[0]


def num(v, digits=0):
    if v is None:
        return "—"
    if digits == 0:
        return str(int(round(v)))
    return ("%." + str(digits) + "f") % v


def faction_of(team, group, country=None):
    if team == 0:
        return "Allies"
    if team == 1:
        return "Axis"
    if team == 2:
        return "Both"
    if country in AXIS:
        return "Axis"
    if country in ALLIES:
        return "Allies"
    return "Both"


def ammo_rounds(items, ammo):
    it = items.get(ammo)
    if not it or it["kind"] != 0:
        return None
    # kind 0 stores the round count as the single kind dword, a float's bits
    return struct.unpack("<f", struct.pack("<i", it["vals"][0]))[0]


def stats_of(item, items, group):
    bits = []
    cls, sub = item["cls1"], item["sub1"]
    if cls == 3:
        bits.append("damage %s" % num(f32(sub, 0x0C)))
        bits.append("%s m/s" % num(f32(sub, 0x30)))
        bits.append("range %s m" % num(f32(sub, 0x34)))
        bits.append("dispersion %s" % num(f32(sub, 0x3C), 2))
        ammo = item["vals"][3] if item["kind"] == 1 and len(item["vals"]) > 3 else -1
        rounds = ammo_rounds(items, ammo) if ammo and ammo > 0 else None
        if rounds:
            bits.append("%s rounds" % num(rounds))
        if ammo and ammo > 0:
            bits.append("ammunition %s" % ammo)
    elif cls == 2:
        bits.append("damage %s" % num(f32(sub, 0x0C)))
        vel = f32(sub, 0x34)
        if vel:
            bits.append("%s m/s" % num(vel))
        expl = f32(sub, 0x58)
        radius = f32(sub, 0x5C)
        if expl:
            bits.append("blast %s" % num(expl))
        if radius:
            bits.append("radius %s m" % num(radius, 1))
        fuse = i32(sub, 0x48)
        if fuse:
            bits.append("fuse %s ms" % fuse)
        ammo = item["vals"][3] if item["kind"] == 1 and len(item["vals"]) > 3 else -1
        if ammo and ammo > 0:
            rounds = ammo_rounds(items, ammo)
            if rounds:
                bits.append("%s rounds" % num(rounds))
            bits.append("ammunition %s" % ammo)
    elif cls == 1:
        bits.append("damage %s" % num(f32(sub, 0x0C)))
        radius = f32(sub, 0x24)
        if radius:
            bits.append("radius %s m" % num(radius, 1))
    elif cls == 0:
        bits.append("damage %s" % num(f32(sub, 0x0C)))
    elif cls == 9:
        bits.append("mission charge")
    bits.append("weight %s kg" % num(item["weight"], 2))
    return "; ".join(bits)


def find_model(name):
    if not name:
        return None
    want = name.lower()
    if not want.endswith(".4ds"):
        want += ".4ds"
    for folder in MODS.glob("*/Models"):
        for p in folder.iterdir():
            if p.name.lower() == want:
                return p
    return None


def key_of(*parts):
    raw = "_".join(str(p) for p in parts if p is not None)
    return re.sub(r"[^A-Za-z0-9]+", "_", raw).strip("_").lower()


def vehicle_note(model):
    path = find_model(model) if model else None
    if not path:
        return "Driving values sit in each mission, not in the model."
    sys.path.insert(0, str(HERE))
    import hd2_4ds as h4
    frames = h4.load(str(path))["frames"]
    if any(f["name"] == "bluur" for f in frames):
        return "Attacks from the air; nobody can board it."
    seats = [f["name"] for f in frames if f["name"].upper().startswith("SEAT")]
    guns = [f["name"] for f in frames if f["name"].upper().startswith("HORT")]
    bits = []
    if seats:
        bits.append("%d seats" % len(seats))
    if guns:
        bits.append("%d guns" % len(guns))
    bits.append("Driving values sit in each mission, not in the model.")
    return "; ".join(bits)


def item_name(item_id, item, texts):
    if item_id in NAME_FALLBACK and item_id in (35, 41, 309, 361, 362, 363, 369):
        # Weapon_Names or the gun's own text wins when present
        pass
    text = item["text"] if item else None
    if item_id in NAME_FALLBACK and item_id in (35, 37, 41, 42, 43, 45, 55, 66, 67, 251, 260, 261, 264):
        return NAME_FALLBACK[item_id]
    if text and text in texts:
        return texts[text]
    if item_id in NAME_FALLBACK:
        return NAME_FALLBACK[item_id]
    if item:
        return item["name"].strip() or str(item_id)
    return str(item_id)


def rows():
    items = merge_tables()
    texts = load_texts()
    out = []
    carried_ids = [i for i in META if META[i][0] not in ("mounted",)]
    for item_id in sorted(set(ORIGINAL) | OURS):
        if item_id not in META or META[item_id][0] == "mounted":
            continue
        item = items.get(item_id)
        if not item:
            continue
        group, country = META[item_id]
        model, fpv = CARRIED.get(item_id, (None, None))
        have = find_model(model) is not None
        out.append({
            "id": item_id, "key": key_of(item_id, model or item_id),
            "kind": "weapon", "group": group,
            "original": "Yes" if item_id in ORIGINAL else "No",
            "name": item_name(item_id, item, texts),
            "faction": faction_of(item["team"], group, country), "country": country,
            "stats": stats_of(item, items, group),
            "model": model if have else None, "fpv": fpv if have else None,
        })
    for item_id, group_country in META.items():
        if group_country[0] != "mounted":
            continue
        item = items.get(item_id)
        if not item and item_id not in ORIGINAL | OURS:
            continue
        group, country = group_country
        name = item_name(item_id, item, texts)
        stats = stats_of(item, items, group) if item else "—"
        models = MOUNTED_MODELS.get(item_id)
        if models:
            for model, label in models:
                have = find_model(model) is not None
                out.append({
                    "id": item_id, "key": key_of(item_id, model),
                    "kind": "static", "group": "mounted",
                    "original": "Yes" if item_id in ORIGINAL else "No",
                    "name": label, "faction": faction_of(item["team"] if item else 3, group, country),
                    "country": country, "stats": stats,
                    "model": model if have else None,
                })
        else:
            out.append({
                "id": item_id, "key": key_of(item_id),
                "kind": "static", "group": "mounted",
                "original": "Yes" if item_id in ORIGINAL else "No",
                "name": name, "faction": faction_of(item["team"] if item else 3, group, country),
                "country": country, "stats": stats, "model": None,
            })
    for model, name, original, faction, country, shipped in VEHICLES:
        have = find_model(shipped) is not None if shipped else False
        out.append({
            "id": model, "key": key_of(model),
            "kind": "vehicle", "group": "vehicles",
            "original": "Yes" if original else "No",
            "name": name, "faction": faction, "country": country,
            "stats": vehicle_note(shipped if have else None),
            "model": shipped if have else None,
        })
    return out


def picture(key, kind):
    small = CATALOG / ("%s_%s_sm.jpg" % (key, kind))
    full = CATALOG / ("%s_%s.jpg" % (key, kind))
    if not small.is_file() or not full.is_file():
        return "—"
    return "[![%s](catalog/%s)](catalog/%s)" % (kind, small.name, full.name)


def write_md(all_rows):
    lines = [
        "# Combat catalog",
        "",
        "Carried weapons, mounted and static guns, and driveable vehicles of Hidden & Dangerous 2,",
        "Sabre Squadron, and this repository. Scenery, uniforms, and guns that have no item are left out.",
        "Weapons that were cut from the game and left traces in its files have [a list of their own](#cut-weapons).",
        "",
        "How to read a row: **Id** is the item number, or the model name when a vehicle has no item.",
        "**Original game** is Yes when the weapon or vehicle is in Hidden & Dangerous 2 or Sabre Squadron.",
        "Stats are the item table's: damage, muzzle velocity, range, dispersion, magazine or belt, weight,",
        "and the ammunition item. Vehicles list seats and guns from the model. Driving values stay out:",
        "they live in each mission, not in the model ([Vehicle_Pipeline.md](Vehicle_Pipeline.md)).",
        "",
        "Pictures are only of models in `mods/`. A thumbnail opens the full JPEG. Weapons have a side view,",
        "a three-quarter view, and the first-person view from the idle clip. Static guns and vehicles have a side",
        "view and a three-quarter view. Paint and theatre variants that are separate models are separate rows.",
        "Original rows whose models this repository did not remake stay text-only.",
        "",
        "Rebuild: `python tools/catalog_render.py` then `python tools/catalog.py`, from the repository root.",
        "The renderer needs numpy and Pillow. Names of the game's weapons are read from a local copy of",
        "the game's English text when it is there, and from `mods/Weapon_Names` always. First-person pictures",
        "use the idle clip of that item: the mod's own when it ships one, otherwise a local unpacked game.",
        "",
    ]
    by = {g: [] for g, _ in GROUPS}
    for row in all_rows:
        by[row["group"]].append(row)
    for group, title in GROUPS:
        lines += ["## " + title, ""]
        if group == "vehicles":
            lines += ["| Id | Original game | Name | Faction | Country | Notes | Side | Three-quarter |",
                      "|---|---|---|---|---|---|---|---|"]
            for row in by[group]:
                pics = (picture(row["key"], "side"), picture(row["key"], "quarter")) if row.get("model") else ("—", "—")
                lines.append("| %s | %s | %s | %s | %s | %s | %s | %s |" % (
                    row["id"], row["original"], row["name"], row["faction"], row["country"],
                    row["stats"], pics[0], pics[1]))
        elif group == "mounted":
            lines += ["| Id | Original game | Name | Faction | Country | Stats | Side | Three-quarter |",
                      "|---|---|---|---|---|---|---|---|"]
            for row in by[group]:
                pics = (picture(row["key"], "side"), picture(row["key"], "quarter")) if row.get("model") else ("—", "—")
                lines.append("| %s | %s | %s | %s | %s | %s | %s | %s |" % (
                    row["id"], row["original"], row["name"], row["faction"], row["country"],
                    row["stats"], pics[0], pics[1]))
        else:
            lines += ["| Id | Original game | Name | Faction | Country | Stats | Side | Three-quarter | First person |",
                      "|---|---|---|---|---|---|---|---|---|"]
            for row in by[group]:
                if row.get("model"):
                    pics = (picture(row["key"], "side"), picture(row["key"], "quarter"), picture(row["key"], "hands"))
                else:
                    pics = ("—", "—", "—")
                lines.append("| %s | %s | %s | %s | %s | %s | %s | %s | %s |" % (
                    row["id"], row["original"], row["name"], row["faction"], row["country"],
                    row["stats"], pics[0], pics[1], pics[2]))
        lines.append("")
    lines += ["## Cut weapons", "",
              "Weapons that Hidden & Dangerous 2 does not have, but whose traces are still in its files.",
              "**Ammunition** is the item number in the game's own `items.sav`. This repository's tables use 207 and 208",
              "for the shells of the 5 cm and 7.5 cm KwK.",
              "",
              "| Name | Faction | Country | Ammunition | What is left |",
              "|---|---|---|---|---|"]
    for name, faction, country, ammo, left in CUT:
        lines.append("| %s | %s | %s | %s | %s |" % (name, faction, country, ammo or "—", left))
    lines.append("")
    DOCS.mkdir(parents=True, exist_ok=True)
    (DOCS / "Combat_Catalog.md").write_text("\n".join(lines), encoding="utf-8", newline="\n")
    print("wrote", DOCS / "Combat_Catalog.md", "rows", len(all_rows))


def main():
    write_md(rows())


if __name__ == "__main__":
    main()
