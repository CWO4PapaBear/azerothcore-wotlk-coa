from pathlib import Path
import argparse
import hashlib
import json
import struct


class DBC:
    def __init__(self, data):
        magic, self.count, self.fields, self.size, strings = struct.unpack_from('<4s4I', data)
        if magic != b'WDBC' or self.size % 4 or len(data) != 20 + self.count * self.size + strings:
            raise ValueError('Invalid DBC layout')
        self.rows = [list(struct.unpack_from('<' + str(self.size // 4) + 'I', data, 20 + i * self.size))
                     for i in range(self.count)]
        self.pool = bytearray(data[20 + self.count * self.size:])
        self.index = {r[0]: r for r in self.rows}
        if len(self.index) != len(self.rows):
            raise ValueError('Duplicate DBC identity')

    def text(self, value):
        offset = len(self.pool)
        self.pool.extend(value.encode('utf-8') + b'\0')
        return offset

    def append(self, row):
        if len(row) * 4 != self.size or row[0] in self.index:
            raise ValueError('DBC identity collision or layout mismatch')
        self.rows.append(row)
        self.index[row[0]] = row

    def encode(self):
        return (struct.pack('<4s4I', b'WDBC', len(self.rows), self.fields, self.size, len(self.pool))
                + b''.join(struct.pack('<' + str(len(r)) + 'I', *r) for r in self.rows) + self.pool)


def generate(inputs, catalog):
    tables = {name: DBC(data) for name, data in inputs.items()}
    expected = {'Spell': 936, 'Item': 32, 'VanityCollection': 308, 'SpellVisual': 128,
                'SpellVisualKit': 152, 'SpellVisualKitModelAttach': 40}
    if any(tables[name].size != size for name, size in expected.items()):
        raise ValueError('Unsupported native layout')
    spells, items, vanity = [tables[n] for n in ('Spell', 'Item', 'VanityCollection')]
    visual, kits, attach = [tables[n] for n in ('SpellVisual', 'SpellVisualKit', 'SpellVisualKitModelAttach')]
    template = spells.index[catalog['template_spell']]
    if template[71:74] != [6, 0, 0] or template[95:98] != [4, 0, 0] or template[40] != 21:
        raise ValueError('Cosmetic aura template changed')
    base_item = items.index[catalog['template_item']]
    base_vanity = next(r for r in vanity.rows if r[1] == catalog['template_item'])
    existing_items = {r[1] for r in vanity.rows}
    next_attach = max(attach.index) + 1
    for entry in catalog['auras']:
        if entry['item'] in existing_items:
            raise ValueError('Vanity item already exists')
        existing_items.add(entry['item'])
        spell = template.copy()
        spell[0] = entry['spell']
        spell[131:133] = [entry['visual'], 0]
        spell[133] = spells.index[entry['sources'][0]][133] or template[133]
        for start in (136, 153, 170, 187):
            spell[start:start + 16] = [0] * 16
        spell[136] = spells.text(entry['name'])
        spell[170] = spells.text('Surrounds you with a lasting cosmetic effect. Grants no combat benefits.')
        spell[187] = spells.text('Cosmetic aura. Grants no combat benefits.')
        spells.append(spell)
        kit = kits.index[entry['source_kit']].copy()
        kit[0] = entry['kit']
        kit[1:3] = [0xFFFFFFFF, 0xFFFFFFFF]
        kit[15:17] = [0, 0]
        kit[17:21] = [0xFFFFFFFF] * 4
        kit[21:] = [0] * (len(kit) - 21)
        kits.append(kit)
        for source in list(attach.rows):
            if source[1] == entry['source_kit']:
                row = source.copy()
                row[0:2] = [next_attach, entry['kit']]
                next_attach += 1
                attach.append(row)
        row = [0] * 32
        row[0], row[4], row[10], row[16] = entry['visual'], entry['kit'], 1, 0xFFFFFFFF
        visual.append(row)
        row = base_item.copy()
        row[0] = entry['item']
        items.append(row)
        row = base_vanity.copy()
        row[0:2] = [entry['vanity_row'], entry['item']]
        row[3] = vanity.text(entry['name'])
        row[42] = vanity.text('Teaches a lasting cosmetic aura inspired by Character Creation. No combat benefits.')
        row[6], row[76] = entry['bazaar_tokens'], entry['spell']
        vanity.append(row)
    return {name: table.encode() for name, table in tables.items()}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--input', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--catalog', type=Path, default=Path(__file__).with_name('catalog.json'))
    args = parser.parse_args()
    names = ('Spell', 'Item', 'VanityCollection', 'SpellVisual', 'SpellVisualKit', 'SpellVisualKitModelAttach')
    inputs = {n: (args.input / (n + '.dbc')).read_bytes() for n in names}
    output = generate(inputs, json.loads(args.catalog.read_text()))
    args.output.mkdir(parents=True, exist_ok=True)
    manifest = {}
    for name, data in output.items():
        (args.output / (name + '.dbc')).write_bytes(data)
        manifest[name] = {'baseline_sha256': hashlib.sha256(inputs[name]).hexdigest(),
                          'candidate_sha256': hashlib.sha256(data).hexdigest()}
    (args.output / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')


if __name__ == '__main__':
    main()
