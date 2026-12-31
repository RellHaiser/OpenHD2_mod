Seven submachine guns the game does not have: Thompson M1928A1, Sten Mk 5, Sten Mk 6(S), Type 100, Beretta M1938A, MAS-38, M3 (overview.jpg)

Item  Gun                Ammunition             Made from the item of
406   Sten Mk 5          190, the Sten's        the Sten Mk 2
423   Sten Mk 6(S)       190, the Sten's        the Sten with silencer
425   Type 100           428, 30 rounds (new)   the Sten Mk 2; damage of the Nambu pistol, which has the same cartridge; the Japanese side's
436   Beretta M1938A     437, 40 rounds (new)   the PPSh-41; damage and sound of the MP 40, which has the same cartridge, a little faster and steadier; the German side's
442   MAS-38             443, 32 rounds (new)   the PPS-43; 7.65 mm Longue as the Modèle 1935A; the Allies' side
450   M3 "Grease Gun"    451, 30 rounds (new)   the PPS-43; damage and sound of the Thompson, which has the same cartridge, slower fire, less accurate; the Allies' side
462   Thompson M1928A1   189, the Thompson's    the M1 Thompson

Models     w_stenmk5, w_stenmk6s, w_thom28, w_type100, w_beretta38, w_mas38, w_m3: first person (fpv) and carried, four levels each
           #FPVSt5* (both Stens), #FPVTh28*, #FPVT100*, #FPVBer38*, #FPVMAS38*, #FPVM3GG*  their first-person animations: the game's for the Sten, the Thompson, the PPSh and the PPS-43, changed to fit each gun
Maps       first person 2048, carried 1024; wi_*, ii_* the pictures for the inventory, 256 x 128
           *_normal.dds, *_specular.dds   relief and shine for OpenHD2, with its option "Normal and specular maps" (off by default) and the SDL_GPU or OpenGL
                                     renderer; the carried guns have the specular map only. Nothing else needs them (85 MB)
Tables     OpenHD2\items.toml   the items for OpenHD2
           items.sav             the same for the original game and OpenHD2 up to 1.13.1: the game's own table with these items added
           FpvAnims.sav          the game's own table with the animations of 406, 423, 425, 436, 442, 450 and 462 added. Everybody needs it
Text       english: the names, texts 31406, 31423, 31425, 31428, 31436, 31437, 31442, 31443, 31450, 31451 and 31462. Other languages: mods/Weapon_Names

Tables_with_MGs_and_pistols   OpenHD2\items.toml and FpvAnims.sav with the items of mods/MG42 (MG 42, MG 34) and mods/New_Pistols as well: take these two
                              in place of the ones in Tables when those guns are installed too. With the rifles and light machine guns as well: mods/Tables_All

Damage, speed and rate of fire are those of the game's guns named above; the weights are their own.
All were carried, aimed, fired and reloaded in the game in single player: with items.sav all but the M3, with items.toml all of them. Not tried: multiplayer.
In multiplayer everyone needs the same item table.

Sights     M1928A1: the Lyman sight folded down, with its open notch. Mk 5: the winged front sight on the barrel. Mk 6(S): a single blade at the front of the
           casing like the Mk 2's, because the Mk 5's sits on the barrel, inside the silencer

Type 100   the pattern of 1944. Its peep hole is 6.4 mm wide instead of 2, so that the target can be seen. It fires at the 10 rounds a second of the game's other guns, not the real 13.
           Its magazine follows the arc of the real one, out of the gun as well

M1938A     Its cocking handle stands still when it fires, as the real one's, and moves only when it is cocked: a part of its own, `gunlock01`, in the model and in the animations. The
           finger is on the rear trigger, the one for bursts, because the game fires bursts

MAS-38     630 mm long. It fires from the open bolt. The cocking plate stays at the rear once the gun is cocked and stands still while it fires. Damage 260, 350 m/s, range 25,
           dispersion 2.3, Sten sound: our choice. Clips of the PPS-43

M3         with its cocking crank, the stock pulled out. The cover of the ejection port, which is the safety too, is open in first person and closed on the carried gun. It is cocked with
           the crank at the right (`safe` in the model and in the animations). 7.5 rounds a second

in_game.jpg shows the Thompson and the Stens with the wood they had before

Made by the scripts in tools/guns/thompson, tools/guns/sten, tools/guns/japan, tools/guns/beretta, tools/guns/french and tools/guns/m3_grease from the shapes in source_models, the relief and shine by tools/gun_maps.py.
