"""BP_TrainingDrone.Footing: the elemental monsters stand on the ground.

Found while filming the final trailer (2026-11-27) and fixed at the author's word the next day: in Play the rigged
monsters (Pyre Lion, Night Fiend, ...) floated 1.3 to 2.3 m over the ground they were placed on.

Why. DroneHover keeps an enemy's lowest point 20 cm over the ground, and took that point from GetActorBounds. A rigged
enemy's `Body` has bounds_scale 2.0 (physis_arche_tools.add_body: "limbs swing outside the rest pose's box"), a box
for culling twice the animal's size about its middle. Its bottom lies half the animal's height under the feet, so the
hover held the feet that far up. Measured in Arche: the lion's feet 181 cm up, the Storm Drake's 269.

What changes. An enemy with Footing 2 is measured by its hull (`Shape`: the static copy every rigged enemy keeps, the
animal's own size) and nothing else (physis_monster_lore: "hover: cm from the ground to the model's middle, so its
feet stand"). And it stands, where the others hover: no 20 cm of air under it, and once it is not in a move it comes
down to the ground instead of resting anywhere in the 60 cm above (measured: a lion that had fought stopped with its
feet 76 cm up; a toad that had not moved, 32 cm). In a move it keeps the 60 cm, so a leap's rise still shows.
On a slope the others are lifted by 0.8 of their larger half width times the slope, so that no edge sinks; one that
stands is lifted by 0.4 of it (its uphill feet sink a little, its downhill feet float a little), and by nothing at
all over a face steeper than 45 degrees: that is a trunk or a rock under its middle, not ground, and the old rule
threw a wide animal metres up over it (the Grove's Seraph, whose lair an oak was scattered on, hung 4.3 m up).

  Footing 0   by its kind (the value every placed enemy has): a body rigged from an SK_MN_ mesh, that is an elemental
              monster, stands; everything else is measured as before. Settled the first time the enemy hovers.
  Footing 1   measured as before, whatever its mesh (a monster meant to ride the air)
  Footing 2   stands on its hull, whatever its mesh

The animals (SK_AE_: motes, medusas, rays, shellbacks, stalkers, the Leviathan) are NOT changed. The same doubled box
lifts them half their height too, but they are air-swimmers and that is where they have swum since they were rigged;
it is the author's to say if they should come down (set Footing 2 on one to see it).

Machines, bosses and Static enemies are untouched: a machine has no rig, so its bounds are its hull already, and the
other two never hover. The Battle Station never calls DroneHover (DroneStuckCheck), so its lion always stood.

Measured in Play on 2026-11-28, the feet of all 28 monsters of the Center, the Conclave, the Grove and Arche at rest:
0 to 15 cm over the ground (before: 152 to 269 in Arche). Animals and machines: the same heights as before. A lion
fought for a minute: her strike lands, its moves hit, the leap still rises; at rest its feet are within 10 cm of the
ground three frames in four, and higher only for the third of a second it takes to come down after a move or off a
rock (it still steps up onto a rock under its middle at once, as every enemy does: one ray finds its ground).

One lair was moved: the Grove's Seraph stood on an oak (the scatter came after the monsters) and was put 3 m aside,
on clear ground: (-19671, 5550) to (-19371, 5610). L_Grove.umap as it was: Saved/Hover/backup.

  python3 Tools/blueprint_logic/standing.py        (the GUI editor running, on a map with no enemies: a compile of
                                                    BP_TrainingDrone empties a loaded level's enemies in memory)
Safe to run again. The function as it was: Saved/Hover/DroneHover.before.dsl; the asset: Saved/Hover/backup.
To check a level: open it, Saved/Grove/pie/start.sh, then
  python3 Saved/Grove/pie/pie.py < Saved/Hover/measure.py    every enemy kind's height over the ground (hull = feet)
  Saved/Hover/shot.sh "Scene Monster Lair 1 0" out.png        a picture of one from the ground
  Saved/Hover/watch.sh "Scene Monster Lair 1 0" 1500 near     its feet's height on every frame of a fight
"""
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import elements as e  # noqa: E402  (its client and helpers)

OLD = '(bind (_origin _boxextent) (`self.GetActorBounds` false))'
MONSTER = ('(`KismetStringLibrary.StartsWith` (`KismetSystemLibrary.GetObjectName` '
           '(`SkeletalMeshComponent.GetSkeletalMeshAsset` (`self.Body`))) "SK_MN_")')
STANDS = '(== (`self.Footing`) 2)'
NEW = """(if (== (`self.Footing`) 0)
    (set `self.Footing` (select `bool` %s :`false` 1 :`true` 2)))
  (bind (_actororigin _actorextent) (`self.GetActorBounds` false))
  (bind (_hullorigin _hullextent _hullradius) (`KismetSystemLibrary.GetComponentBounds` (`self.Shape`)))
  (bind _origin (select `bool` %s :`false` _actororigin :`true` _hullorigin))
  (bind _boxextent (select `bool` %s :`false` _actorextent :`true` _hullextent))""" % (MONSTER, STANDS, STANDS)


def stand():
    """No hover gap for an enemy that stands, and no resting in the air once its move is over. The two numbers are
    found in the function as it reads now (a read renames its bindings), each in the one place it can be."""
    code, _ = e.read(e.D, 'DroneHover')
    if code is None:
        e.FAILED.append('DroneHover not read')
        return
    gap = re.findall(r'\(\.z _impactpoint\)\)\) 20\.0\)', code)
    band = re.findall(r'\(elif \(> _returnvalue\w* \(\+ _returnvalue\w* 60\.0\)\)', code)
    if 'self.Move' not in code and (len(gap) != 1 or len(band) != 1):
        e.FAILED.append('DroneHover: %d gaps, %d bands' % (len(gap), len(band)))
        return
    e.edit(e.D, 'DroneHover', 'self.Move', [
        (gap[0], gap[0].replace('20.0)', '(select `bool` %s :`false` 20.0 :`true` 0.0))' % STANDS)),
        (band[0], band[0].replace('60.0))', '(select `bool` (and %s (== (`self.Move`) 0)) :`false` 60.0 :`true` 1.0)))' % STANDS))]
           if 'self.Move' not in code else [])


def slope():
    """The slope rule for an enemy that stands: half the lift, and none over a face steeper than 45 degrees."""
    code, _ = e.read(e.D, 'DroneHover')
    if code is None:
        e.FAILED.append('DroneHover not read')
        return
    if '(.z _normal) 0.7' in code:
        print('BP_TrainingDrone DroneHover already has its slope rule')
        return
    share = '(* (* 0.8 (select'
    steep = ('(/ (`KismetMathLibrary.VSize` (`KismetMathLibrary.MakeVector` (.x _normal) (.y _normal))) '
             '(select `bool` (> (.z _normal) 0.3) :`false` 0.3 :`true` (.z _normal)))')
    e.edit(e.D, 'DroneHover', '(.z _normal) 0.7', [
        (share, '(* (* (select `bool` %s :`false` 0.8 :`true` 0.4) (select' % STANDS),
        (steep, '(select `bool` (and %s (< (.z _normal) 0.7)) :`false` %s :`true` 0.0)' % (STANDS, steep))])


def main():
    e.client.initialize()   # without a session the editor answers every call with HTTP 400
    e.var(e.D, 'Footing', 'int', True)
    e.edit(e.D, 'DroneHover', 'self.Footing', [(OLD, NEW)])
    if not e.FAILED:
        stand()
    if not e.FAILED:
        slope()
    if e.FAILED:
        sys.exit('stopped, nothing compiled: %s' % e.FAILED)
    e.compile_and_save(e.D)
    print('done')


if __name__ == '__main__':
    main()
