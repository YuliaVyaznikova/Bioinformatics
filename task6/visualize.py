"""Рисунки для расчёта 5IKQ. Геометрия бокса передаётся из ноутбука."""
import argparse
import ast
import csv
from itertools import product
from pathlib import Path

import pymol
from pymol import cmd
from pymol.cgo import CYLINDER


def scene():
    cmd.reinitialize()
    cmd.bg_color('white')
    cmd.viewport(1500, 1000)
    for name, value in {
        'ray_opaque_background': 1, 'orthoscopic': 1, 'ray_shadows': 0,
        'ambient': 0.48, 'specular': 0.24, 'shininess': 26, 'depth_cue': 0,
        'ray_trace_fog': 0, 'antialias': 2, 'cartoon_fancy_helices': 1,
        'cartoon_smooth_loops': 1, 'stick_quality': 22, 'sphere_quality': 3,
        'label_color': '0x122844', 'label_outline_color': 'white',
        'label_font_id': 7, 'label_size': 37, 'float_labels': 1
    }.items():
        cmd.set(name, value)


def protein(root, detail=False):
    cmd.load(str(root / 'DOCKING/5IKQ_prot_A.pdb'), 'cox')
    cmd.hide('everything')
    cmd.show('cartoon', 'cox')
    if detail:
        cmd.color('0xBDCFDE', 'cox')
        cmd.set('cartoon_transparency', 0.67, 'cox')
    else:
        cmd.color('0x7EA4C4', 'cox')
        cmd.color('0x127B91', 'cox and ss H')
        cmd.color('0x324E83', 'cox and ss S')


def molecule(path, carbon='0xF39418', spheres=False):
    cmd.load(str(path), 'lig')
    cmd.hide('everything', 'lig')
    cmd.show('sticks', 'lig')
    cmd.set('stick_radius', 0.145 if spheres else 0.18, 'lig')
    cmd.set('valence', 0, 'lig')
    if spheres:
        cmd.show('spheres', 'lig')
        cmd.set('sphere_scale', 0.225, 'lig')
    for element, color in [('C', carbon), ('O', '0xD92343'), ('F', '0x00B983'),
                           ('N', '0x3064C7'), ('H', '0xF3F4F7'), ('Cl', '0x29BD62')]:
        cmd.color(color, f'lig and elem {element}')


def grid(center, size):
    # Рёбра параллельны координатным осям PDB. Каждая вершина соединена
    # с тремя соседними вершинами, каждое ребро записано один раз.
    corners = {signs: [x + sign * length / 2 for x, sign, length in zip(center, signs, size)]
               for signs in product([-1, 1], repeat=3)}
    edges = []
    color = [0.85, 0.12, 0.24]
    for signs, start in corners.items():
        for axis, sign in enumerate(signs):
            if sign < 0:
                end = corners[signs[:axis] + (1,) + signs[axis + 1:]]
                edges.extend([CYLINDER, *start, *end, 0.071, *color, *color])
    cmd.load_cgo(edges, 'box')


def render(root, center, size):
    images = root / 'IMAGES'
    images.mkdir(exist_ok=True)

    def save(name):
        file = images / f'{name}.png'
        cmd.png(str(file), width=1500, height=1000, dpi=180, ray=1)
        assert file.stat().st_size > 0
        print(file.name)

    scene()
    protein(root)
    cmd.orient('cox')
    cmd.zoom('cox', -10)
    save('target')

    scene()
    molecule(root / 'LIGAND/IBUF.sdf', spheres=True)
    # Ракурс, в котором видны оба атома кислорода и атом фтора.
    rotation = (0.900125, 0.376481, -0.219173, 0.278301, -0.884025,
                -0.375564, -0.335148, 0.277059, -0.900508)
    cmd.set_view(rotation + tuple(cmd.get_view()[9:]))
    cmd.zoom('lig', -0.48)
    save('ligand')

    scene()
    protein(root, detail=True)
    molecule(root / 'DOCKING/JMS_A.pdb', carbon='0x455975')
    grid(center, size)
    cmd.turn('y', 28)
    cmd.turn('x', -18)
    cmd.zoom('box', 4.7)
    cmd.clip('slab', 45)
    save('gridbox')

    scene()
    protein(root, detail=True)
    molecule(root / 'DOCKING/IBUF/IBUF_1.pdb', spheres=True)
    cmd.select('pocket', 'cox and resi 120+355+385+387 and not hydro and (sidechain or name CA)')
    cmd.show('sticks', 'pocket')
    cmd.set('stick_radius', 0.135, 'pocket')
    cmd.color('0x218398', 'pocket and elem C')
    cmd.color('0x385CD1', 'pocket and elem N')
    cmd.color('0xCB3050', 'pocket and elem O')
    for number, name in [(120, 'Arg120'), (355, 'Tyr355'), (385, 'Tyr385'), (387, 'Trp387')]:
        atom = f'cox and resi {number} and name CG'
        cmd.label(atom, repr(name))
        cmd.set('label_position', {120: [-2, 0, 0], 355: [-2, 0, 0],
                                   385: [0, -2.35, 0], 387: [0, 2.7, 0]}[number], atom)
    with (root / 'INTERACTION/IBUF/IBUF_1_interpt.csv').open() as table:
        for record in csv.DictReader(table):
            if record['BOND'] in ('HBOND', 'SALTBRIDGE'):
                a = ast.literal_eval(record['LIGCOO'])
                b = ast.literal_eval(record['PROTCOO'])
                dashes = []
                color = [0.35, 0.17, 0.62]
                for i in range(1, 10, 2):
                    pts = [x + (y - x) * step / 11 for step in (i, i + 1)
                           for x, y in zip(a, b)]
                    dashes.extend([CYLINDER, *pts, 0.048, *color, *color])
                cmd.load_cgo(dashes, 'contact' + record['RESNR'])
    cmd.orient('lig')
    cmd.turn('x', -22)
    cmd.turn('y', -2)
    cmd.zoom('lig', 5.3)
    cmd.move('x', -1.0)
    cmd.clip('slab', 22)
    save('docking')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--job-dir', type=Path, required=True)
    parser.add_argument('--center', type=float, nargs=3, required=True)
    parser.add_argument('--size', type=float, nargs=3, required=True)
    args = parser.parse_args()
    pymol.finish_launching(['pymol', '-cq'])
    print('PyMOL', cmd.get_version()[0])
    render(args.job_dir.resolve(), args.center, args.size)
