import argparse
from pathlib import Path

import pymol

pymol.finish_launching(['pymol', '-cq'])
from pymol import cmd

parser = argparse.ArgumentParser()
parser.add_argument('--job-dir', type=Path, required=True)
parser.add_argument('--center', type=float, nargs=3, required=True)
parser.add_argument('--size', type=float, nargs=3, required=True)
args = parser.parse_args()
root = args.job_dir.resolve()
images = root / 'IMAGES'
images.mkdir(exist_ok=True)


def reset():
    cmd.reinitialize()
    cmd.set('bg_rgb', [1, 1, 1])
    cmd.set('ray_opaque_background', 1)


def save(filename):
    cmd.png(str(images / filename), width=1400, height=1000, dpi=200, ray=1)


reset()
cmd.load(str(root / 'DOCKING' / '5IKQ_prot_A.pdb'), 'target')
cmd.hide('everything')
cmd.show('cartoon')
cmd.color('lightblue', 'target')
cmd.orient('target')
cmd.zoom('target', 1)
save('target.png')

reset()
cmd.load(str(root / 'LIGAND' / 'IBUF.sdf'), 'ligand')
cmd.hide('everything')
cmd.show('sticks')
cmd.set('stick_radius', 0.15, 'ligand')
cmd.color('green', 'ligand and elem C')
cmd.color('red', 'ligand and elem O')
cmd.color('cyan', 'ligand and elem F')
cmd.color('white', 'ligand and elem H')
cmd.orient('ligand')
cmd.zoom('ligand', 1)
save('ligand.png')

reset()
cmd.load(str(root / 'DOCKING' / '5IKQ_prot_A.pdb'), 'target')
cmd.load(str(root / 'DOCKING' / 'JMS_A.pdb'), 'native')
cmd.hide('everything')
cmd.show('cartoon', 'target')
cmd.show('sticks', 'native')
cmd.color('lightblue', 'target')
cmd.color('grey', 'native and elem C')
cmd.color('red', 'native and elem O')
cmd.color('blue', 'native and elem N')
cmd.color('green', 'native and elem Cl')
points = [
    tuple(args.center[i] + signs[i] * args.size[i] / 2 for i in range(3))
    for signs in [(-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1),
                  (-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)]
]
for pos in points:
    cmd.pseudoatom('gridbox', pos=pos)
for a, b in [(1, 2), (2, 3), (3, 4), (4, 1), (5, 6), (6, 7), (7, 8), (8, 5),
             (1, 5), (2, 6), (3, 7), (4, 8)]:
    cmd.bond(f'gridbox and index {a}', f'gridbox and index {b}')
cmd.hide('everything', 'gridbox')
cmd.show('lines', 'gridbox')
cmd.set('line_width', 6)
cmd.set('line_color', 'red')
assert cmd.count_atoms('gridbox') == 8
cmd.orient('native')
cmd.zoom('native', 10)
save('gridbox.png')

reset()
cmd.load(str(root / 'DOCKING' / '5IKQ_prot_A.pdb'), 'target')
cmd.load(str(root / 'DOCKING' / 'IBUF' / 'IBUF_1.pdb'), 'docked')
cmd.hide('everything')
cmd.show('cartoon', 'target')
cmd.show('sticks', 'byres (target within 3.5 of docked)')
cmd.show('sticks', 'docked')
cmd.set('cartoon_transparency', 0.4, 'target')
cmd.set('stick_radius', 0.18, 'docked')
cmd.color('lightblue', 'target')
cmd.color('orange', 'docked and elem C')
cmd.color('red', 'docked and elem O')
cmd.color('cyan', 'docked and elem F')
cmd.label('target and resi 120+355 and name CA', 'resi')
cmd.set('label_size', 18)
cmd.set('label_color', 'black')
cmd.orient('docked')
cmd.zoom('docked', 10)
save('docking.png')

for filename in ('target.png', 'ligand.png', 'gridbox.png', 'docking.png'):
    assert (images / filename).stat().st_size > 0
    print(images / filename)
