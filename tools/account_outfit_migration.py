import json
from pathlib import Path


def clip_name(value, size):
    return value.encode('utf-8')[:size].decode('utf-8', errors='ignore').rstrip(' ')


def plan_outfits(rows):
    planned = []
    used = {}
    identical = {}
    reserved = {(int(account), name.rstrip(' ')) for account, guid, character, name, appearances in rows}
    for account, guid, character, name, appearances in sorted(rows, key=lambda r: (int(r[0]), int(r[1]), r[3].encode('utf-8'))):
        account, guid = int(account), int(guid)
        if account <= 0 or guid <= 0 or not name or any(ord(c) < 32 for c in name):
            raise ValueError('Invalid legacy outfit ownership or name')
        key = (account, name.rstrip(' '), appearances)
        if key in identical:
            continue
        candidate = clip_name(name, 64)
        if (account, candidate.rstrip(' ')) in used:
            number = 1
            while True:
                suffix = ' [' + character + ('' if number == 1 else ' ' + str(number)) + ']'
                suffix = clip_name(suffix, 48)
                candidate = clip_name(name, 64 - len(suffix.encode('utf-8'))) + suffix
                identity = (account, candidate.rstrip(' '))
                if identity not in used and identity not in reserved:
                    break
                number += 1
        if not candidate:
            raise ValueError('Empty migrated outfit name')
        used[(account, candidate.rstrip(' '))] = appearances
        identical[key] = candidate
        planned.append([account, candidate, appearances])
    return planned


def insert_sql(planned):
    if not planned:
        return ''
    values = []
    for account, name, appearances in planned:
        values.append('(' + str(account) + ', CONVERT(0x' + name.encode().hex() + ' USING utf8mb4), '
                      + ("''" if not appearances else 'CONVERT(0x' + appearances.encode().hex() + ' USING utf8mb4)') + ')')
    return 'INSERT INTO `account_appearance_outfit` (`account_id`, `name`, `appearances`) VALUES\n' + ',\n'.join(values) + ';\n'


def prepare(source, schema, output):
    rows = json.loads(Path(source).read_text())
    planned = plan_outfits(rows)
    Path(output).write_text('USE `acore_characters`;\n' + Path(schema).read_text() + '\nSTART TRANSACTION;\n' + insert_sql(planned))
    return len(rows), len(planned)
