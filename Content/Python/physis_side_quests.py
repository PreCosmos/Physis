"""Every side quest in the game, for the pause menu's Quests page (Tools/blueprint_logic/side_quests.py draws them).

Author, 2026-11-17: "scan the whole game for sidequest. Then make a Side Quests submenu under the Quests menu and make the
quests appear there with a description as they are given. We also need a Completed quests section".

What the scan found: nine requests, each asked by a person and paid by the same person (the PEOPLE tables of
physis_conclave_lore.py, physis_grove_lore.py and physis_arche_lore.py: a row <Key> who asks, and a row <Key>Thanks who
appears once the thing is held). The station and the Center have none: nobody there asks for anything (the Center's
vaults and caches are optional, but they are found, not given).

How the game already marks them, in BP_Physis.Flags:
  given    the asker's own token (',orsolya,'), set at the end of their greeting
  held     the thing's token (',seedpod,'; for three-part things ',pages,' once ',page1,' ',page2,' ',page3,' are held)
  done     ',met_<Key>Thanks,', set by BP_NPC.TalkReward when the person thanks her
A quest shows under Side Quests from `given` (or from the first part found, if she finds one before she is asked)
until `done`, then under Completed.

Row: world, title, given, held, parts (the tokens of a three-part thing, else ()), done, description, what to do once
it is held, reward. Text lines are split with '~' and kept under 62 characters, the width of a column.
"""

QUESTS = (
    ('The Conclave', 'The Starlace Seed Pod', ',orsolya,', ',seedpod,', (), ',met_OrsolyaThanks,',
     'Orsolya Fenn, at the Wellspring, left her best seed pod~drying on the Reservoir island when the swarm came.~Bring it back to her.',
     'You have the seed pod. Return to Orsolya at the Wellspring.', 'Health Augmentation'),
    ('The Conclave', 'The Ledger\'s Lost Pages', ',petra,', ',pages,', (',page1,', ',page2,', ',page3,'), ',met_PetraThanks,',
     'Three pages of the Ledger of Names blew out of the Archive:~one toward the Terraces, one toward the Reservoir, one into~the Old Quarter. Bring them to Petra Lune at the Archive.',
     'You have all three. Return to Petra at the Archive.', 'Pistol Augmentation'),
    ('The Conclave', 'Tamsin\'s Kite', ',tamsin,', ',kite,', (), ',met_TamsinThanks,',
     'Tamsin\'s kite is stuck at the top of the Terraces, past the~red walls the AL made. She has promised her jar of crystals.',
     'You have the kite. Return to Tamsin in the Commons.', '60 Divinity'),
    ('The Conclave', 'Halden-7\'s Memory Core', ',halden,', ',core,', (), ',met_HaldenThanks,',
     'Halden-7 left his memory core in a socket by the Foundry~furnaces when the swarm came. It holds forty years of the~Conclave.',
     'You have the core. Return to Halden-7 at the Mendery.', 'Defense Augmentation'),
    ('The Wounded Grove', 'The Seed Canisters', ',wick,', ',cans,', (',can1,', ',can2,', ',can3,'), ',met_WickThanks,',
     'Three canisters of the seed bank were out when the wall~sealed: one in Old Town, one on a roof in the drowned campus,~one up in the great trees. Bring them to Wick at the camp.',
     'You have all three. Return to Wick at the field camp.', 'Agility Augmentation'),
    ('The Wounded Grove', 'Burr\'s Coupling Pin', ',burr,', ',pin,', (), ',met_BurrThanks,',
     'Burr has held up the fallen overpass for nine years. His~coupling pin went into the lake with his hauler, on the~campus side.',
     'You have the pin. Return to Burr under the overpass.', 'Defense Augmentation'),
    ('Arche', 'Ilun\'s Chime', ',ilun,', ',chime,', (), ',met_IlunThanks,',
     'Ilun, keeper of the Cisterns, hung a chime on the pinnacle~by the Crystal Garden\'s Mirror. It fell when the stair went.',
     'You have the chime. Return to Ilun at the Hearthold.', 'Defense Augmentation'),
    ('Arche', 'The Leaves of the Record', ',oreth,', ',tablets,', (',tab1,', ',tab2,', ',tab3,'), ',met_OrethThanks,',
     'Three leaves of the city\'s record were lost with the Makers\'~Row: one by the Ossuary, one on the Middle Tier, one on top~of the Galleries. Bring them to Oreth at the Hearthold.',
     'You have all three. Return to Oreth at the Hearthold.', 'Agility Augmentation'),
    ('Arche', 'The Last Seedstone', ',sael,', ',seedstone,', (), ',met_SaelThanks,',
     'One seedstone of the Crystal Garden is left, on the Mirror\'s~island in the Cisterns. Sael wants to plant it at the~Hearthold.',
     'You have the seedstone. Return to Sael at the Hearthold.', 'Pistol Augmentation'),
    # Levels 6 to 15 (final sweep, 2026-11-29: the page stopped at Arche). Each is a person's request and the same person's
    # thanks, as above; the parts of a three-part thing are not counted here, so the page shows them from `given` to `done`.
    ('Halcyon', 'The Burned Shelves', ',petra_h,', ',shelves,', (), ',met_PetraHThanks,',
     'Petra Lune wants the library\'s reading room opened. Three~shelves stand before its door, in the past. Read them, and~the lock will remember they were never burned.',
     'The reading room is open. Return to Petra Lune.', 'Pistol Augmentation'),
    ('Halcyon', 'Ledger\'s Logbook', ',ledger,', ',logbook,', (), ',met_LedgerThanks,',
     'Ledger left a field logbook on Lighthouse Point, by the~lamp, when the Tide Guard came round the headland. Eleven~years of readings.',
     'You have the logbook. Return to Ledger.', 'Defense Augmentation'),
    ('Hesper', 'The Speaking Stones', ',liss,', ',hs_stones,', (), ',met_LissThanks,',
     'The Vigil sealed the Hall\'s three speaking stones in the~tone. Liss asks you to hold your note at each, in the Hall~east of the Long Terrace.',
     'The stones have spoken. Return to Liss.', 'Agility Augmentation'),
    ('Hesper', 'Tavor\'s Fork', ',tavor,', ',tuningfork,', (), ',met_TavorThanks,',
     'Tavor the bell-wright dropped his tuning fork at the foot~of the Spire when the Choir came round it.',
     'You have the fork. Return to Tavor.', 'Defense Augmentation'),
    ('Hesper', 'Anwe\'s Flute', ',anwe,', ',reedflute,', (), ',met_AnweThanks,',
     'Anwe cut a flute from the reeds by the last pool on the~Terraces, and dropped it there when the Choir came.',
     'You have the flute. Return to Anwe.', 'Pistol Augmentation'),
    ('Morrow', 'The Crew in the Ice House', ',corin,', ',mw_crew,', (), ',met_CorinThanks,',
     'Three of Corin Vell\'s crew stand Stilled at the door of the~old ice house, up the lane past the orchards, east.~Corin asks you to sit with them.',
     'They are awake. Return to Corin.', 'Pistol Augmentation'),
    ('Morrow', 'Pilgrim\'s Satchel', ',pilgrim,', ',satchel,', (), ',met_PilgrimThanks,',
     'Pilgrim has walked the route four hundred and twelve times,~carrying nothing. The satchel is at the Telegraph House.',
     'You have the satchel. Return to Pilgrim.', 'Defense Augmentation'),
    ('Asteria', 'The Star-Stones', ',ithril,', ',as_stones,', (), ',met_IthrilThanks,',
     'The Shroud\'s dark sealed the Hall\'s three star-stones.~Ithril asks you to hold your note on each. The Hall is east~of the Lamplit Way, down the lane between the old houses.',
     'The Hall is open. Return to Ithril.', '40 Divinity'),
    ('Asteria', 'Wend\'s Lens', ',wend,', ',lens,', (), ',met_WendThanks,',
     'Wend left the best lens on top of the Watch Rock, the night~the stair came apart.',
     'You have the lens. Return to Wend.', '40 Divinity'),
    ('The Threshold', 'The First Night\'s Log', ',petra_t,', ',th_logs,', (), ',met_PetraThanksThreshold,',
     'The log of the night the Ear first heard Divinity was kept~on three plates. Petra Lune asks you to bring them home to~the observers\' first rooms.',
     'The rooms are open. Return to Petra Lune.', '40 Divinity'),
    ('The Threshold', 'The Ear\'s First Drum', ',ledger_t,', ',th_drum,', (), ',met_LedgerThanksThreshold,',
     'Ledger came for the Ear\'s first recording drum. It was~carried up to the Mast, and lies at the foot of its rock.',
     'You have the drum. Return to Ledger.', '80 Divinity'),
    ('Ardent', 'Tally\'s Waybill', ',tally_a,', ',ad_waybill,', (), ',met_TallyThanks,',
     'Tally loads a noon train that no longer runs. The last~waybill, in the signal box by the cell shed, says where it~was going.',
     'You have the waybill. Return to Tally.', '80 Divinity'),
    ('Ardent', 'The Lake That Was', ',petra_a,', ',ad_lake,', (), ',met_PetraLake,',
     'Petra Lune wants the lake in the record. Read the old shore~west of the town, by the boathouse: the beach, the slipway,~the regatta pier.',
     'You have read all three. Return to Petra Lune.', '40 Divinity'),
    ('Aithra', 'The Fair-Weather Chime', ',tirren_a,', ',ai_chime,', (), ',met_TirrenThanks,',
     'Tirren has never heard the fair-weather chime. It is in the~bell house past the hall, behind the Ward\'s lattice.',
     'You have the chime. Return to Tirren.', '80 Divinity'),
    ('Aithra', 'The Sky Over Aithra', ',neris_a,', ',ai_sky,', (), ',met_NerisSky,',
     'Neris asks you to read three places on the old steps where~the city looked at its sky: the kite steps, the singer\'s~stone, the terrace.',
     'You have read all three. Return to Neris.', '40 Divinity'),
    ('Fallow', 'The City Before', ',maren_f,', ',fa_record,', (), ',met_MarenRecord,',
     'Maren Holt grew up here. Read the Old Quarter for her,~west of the square: the market, the tram stop by the~school, the school gate.',
     'You have read all three. Return to Maren.', '40 Divinity'),
    ('Fallow', 'The Seed Tin', ',tiller_f,', ',fa_seed,', (), ',met_TillerThanks,',
     'Tiller has lost three of the orchard\'s forty-four trees.~The seed tin is in the kiosk across the square, behind the~Order\'s lattice.',
     'You have the tin. Return to Tiller.', '80 Divinity'),
    ('Eschatia', 'The Night of the Count', ',vaelun_e,', ',es_record,', (), ',met_VaelunRecord,',
     'Vaelun wants an account of the night of 2301. The mountain~remembers it on three terraces: the council, the word, the~watchers at their glass. Read them.',
     'You have read all three. Return to Vaelun.', '40 Divinity'),
    ('Eschatia', 'The Song Bowl', ',ione_e,', ',es_bowl,', (), ',met_IoneThanks,',
     'Ione\'s song bowl is in the bower on the first terrace, west~along the walk, behind the Watch\'s lattice.',
     'You have the bowl. Return to Ione.', '80 Divinity'),
    ('Mneme', 'The Tern\'s Nameplate', ',cassian_m,', ',mn_plate,', (), ',met_CassianThanksM,',
     'Cassian would like the Tern\'s nameplate. It is in a locker~off the Curlew, east of the road, this side of the Rift,~behind the Watch\'s lattice.',
     'You have the nameplate. Return to Cassian at the Lee.', '80 Divinity'),
    ('Mneme', 'The First Four Minutes', ',kairos_m,', ',mn_record,', (), ',met_KairosRecordM,',
     'Kairos wants the fleet\'s last four minutes for the record.~Three wrecks hold them: the Curlew, this side of the Rift;~beyond it, the Fulmar (south-east of the Field) and the~Godwit. Read them.',
     'You have read all three. Return to Kairos.', '40 Divinity'),
)
