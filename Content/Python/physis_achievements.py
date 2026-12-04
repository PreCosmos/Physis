"""Steam achievements: one table for the game's logic, the pause menu's list and what is typed into Steamworks.

Author, 2026-11-29: "add Steam achievements in the game in all levels where it's appropriate. Also give me the list of
achievements so I can put them in Steam."

Every achievement is read off what the game already keeps: BP_Physis.Flags (the tokens of her progress), LogData (the
Logbook) and the two switches the first map has had since October (AchStation, AchSwift). Nothing new is tracked but
two tokens for things done in a fight (,ach_parry, ,ach_guard,). Tools/blueprint_logic/achievements.py writes the
logic from this table; Tools/steam/achievements.py writes the list and the icons for Steamworks.

Row: API name (typed into Steamworks exactly), name, description, hidden on Steam until unlocked, condition, and the
level whose picture its icon is cut from (Tools/steam/achievements.py).
Conditions: ('var', 'AchStation') a switch of BP_Physis; ('all', tokens) every token held; ('count', tokens, n) at
least n of them held; ('log', titles) every title in the Logbook; ('logcount', n) at least n Logbook entries.
"""
import physis_side_quests

REQUESTS = tuple(row[5] for row in physis_side_quests.QUESTS)          # ',met_<Key>Thanks,': a side request finished
TANKS = tuple(',aug_hp%d,' % k for k in range(1, 25))                   # the Health Augmentations of all fifteen levels
CREATURES = ('Pyre Lion', 'Storm Drake', 'Gale Mantis', 'Rime Mammoth', 'Gloom Toad', 'Seraph', 'Night Fiend')

ACHIEVEMENTS = (
    # ---- the story: one for each level, in play order (none can be missed)
    ('ACH_PHYSIS_STATION', 'Meridian Holds', 'Finish Meridian Station.', False, ('var', 'AchStation'), 'L_BattleStation'),
    ('ACH_PHYSIS_SWIFT', 'Swift as Light', 'Finish Meridian Station in under 10 minutes.', False, ('var', 'AchSwift'), 'L_BattleStation'),
    ('ACH_PHYSIS_CENTER', 'Learning Herself', 'Learn Settle at the Center of the Universe.', False, ('all', (',settle,',)), 'L_CenterOfTheUniverse'),
    ('ACH_PHYSIS_CONCLAVE', 'The Spine Burns Again', 'Stop the AL Shepherd at the Conclave.', False, ('all', (',shepherd,',)), 'L_Conclave'),
    ('ACH_PHYSIS_GROVE', 'The Grove Breathes', 'Bring down the Warden of the Deeproot Array.', False, ('all', (',warden,',)), 'L_Grove'),
    ('ACH_PHYSIS_ARCHE', 'City of the Descent', 'Quiet the Sundering Lens over Kathodos.', False, ('all', (',sunderer,',)), 'L_Arche'),
    ('ACH_PHYSIS_HALCYON', 'Fourteen Past Seven', 'Bring down the Keel and let the sea back into Port Halcyon.', False, ('all', (',keel,',)), 'L_Halcyon'),
    ('ACH_PHYSIS_HESPER', 'A Voice of Its Own', 'Silence the Concord over Hesper.', False, ('all', (',cantor,',)), 'L_Hesper'),
    ('ACH_PHYSIS_MORROW', 'The Valley After Morning', 'Sit with the Unrisen until morning comes to Morrow.', False, ('all', (',unrisen,',)), 'L_Morrow'),
    ('ACH_PHYSIS_ASTERIA', 'Hidden Stars', 'Sit with the Averted until the stars come back to Asteria.', False, ('all', (',averted,',)), 'L_Asteria'),
    ('ACH_PHYSIS_THRESHOLD', 'The Reckoning', 'Bring both peoples to one table at the Threshold.', False, ('all', (',reckoning,',)), 'L_Threshold'),
    ('ACH_PHYSIS_ARDENT', 'Ordinary Matter', 'Still the Kiln on the Burning Plain.', False, ('all', (',kiln,',)), 'L_Ardent'),
    ('ACH_PHYSIS_AITHRA', 'The Mantle Opens', 'Still the storm over Aithra.', False, ('all', (',mantle,',)), 'L_Aithra'),
    ('ACH_PHYSIS_FALLOW', 'The City Given Back', 'Silence the Cipher over Fallow.', False, ('all', (',cipher,',)), 'L_Fallow'),
    ('ACH_PHYSIS_ESCHATIA', 'The Far Terraces', 'Draw the Pale in on Eschatia.', False, ('all', (',pale,',)), 'L_Eschatia'),
    ('ACH_PHYSIS_WEIGHT', 'Necessary', 'Hold The Weight on the Moon of the Eleven.', True, ('all', (',stay,',)), 'L_Mneme'),
    ('ACH_PHYSIS_MEMORIAL', 'The Hard Way', 'Set the last stone of the memorial.', True, ('all', (',mn_stone,',)), 'L_Mneme'),
    ('ACH_PHYSIS_CREATION', 'She Began', 'See the story of Physis to its end.', True, ('all', (',physis_done,',)), 'L_Mneme'),
    # ---- what a player may or may not do on the way
    ('ACH_PHYSIS_PARRY', 'Turned Aside', 'Parry an attack.', False, ('all', (',ach_parry,',)), 'L_BattleStation'),
    ('ACH_PHYSIS_GUARD', 'The Right Question', 'Defeat a guarded enemy after opening its guard with the ability it asks for.', False, ('all', (',ach_guard,',)), 'L_Halcyon'),
    ('ACH_PHYSIS_REQUEST', 'Someone Asked', 'Finish a side request.', False, ('count', REQUESTS, 1), 'L_Conclave'),
    ('ACH_PHYSIS_REQUESTS', 'Worth Understanding', 'Finish fifteen side requests.', False, ('count', REQUESTS, 15), 'L_Hesper'),
    ('ACH_PHYSIS_COMPOSURE', 'Composure', 'Find twelve Health Augmentations.', False, ('count', TANKS, 12), 'L_CenterOfTheUniverse'),
    ('ACH_PHYSIS_CREATURES', 'Seven Elements', 'Scan all seven elemental creatures.', False, ('log', CREATURES), 'L_Arche'),
    ('ACH_PHYSIS_LOG100', 'Divinity Sense', 'Record 100 entries in the Logbook.', False, ('logcount', 100), 'L_Grove'),
    ('ACH_PHYSIS_LOG300', 'The Universe Noticing Itself', 'Record 300 entries in the Logbook.', False, ('logcount', 300), 'L_Threshold'),
)


def condition(cond, flags, log, var):
    """The Blueprint text of a row's condition. `flags` and `log` are the expressions that give Flags and LogData where
    it is written; `var` % a switch's name gives that switch."""
    has = lambda token: '(`KismetStringLibrary.Contains` %s "%s")' % (flags, token)
    def chain(op, items):
        out = items[-1]
        for item in reversed(items[:-1]):
            out = '(%s %s %s)' % (op, item, out)
        return out
    kind = cond[0]
    if kind == 'var':
        return var % cond[1]
    if kind == 'all':
        return chain('and', [has(t) for t in cond[1]])
    if kind == 'count':
        if cond[2] == 1:
            return chain('or', [has(t) for t in cond[1]])
        return '(>= %s %d)' % (chain('+', ['(select `bool` %s :`false` 0 :`true` 1)' % has(t) for t in cond[1]]), cond[2])
    if kind == 'log':
        return chain('and', ['(`KismetStringLibrary.Contains` %s "^%s^")' % (log, title) for title in cond[1]])
    if kind == 'logcount':
        return '(>= (`KismetArrayLibrary.Array_Length` (`KismetStringLibrary.ParseIntoArray` %s "@" true)) %d)' % (log, cond[1])
    raise ValueError(cond)
