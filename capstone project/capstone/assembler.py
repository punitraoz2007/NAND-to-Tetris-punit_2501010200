"""assembler.py - Hack assembler (Nand to Tetris, Capstone)
Roll no: 2501010200    K = 0    Extra feature: symbols.txt (K mod 3 = 0)
Usage:   python assembler.py Prog.asm      (writes Prog.hack)
"""
import sys

COMP = {
    '0': '0101010', '1': '0111111', '-1': '0111010',
    'D': '0001100', 'A': '0110000', 'M': '1110000',
    '!D': '0001101', '!A': '0110001', '!M': '1110001',
    '-D': '0001111', '-A': '0110011', '-M': '1110011',
    'D+1': '0011111', 'A+1': '0110111', 'M+1': '1110111',
    'D-1': '0001110', 'A-1': '0110010', 'M-1': '1110010',
    'D+A': '0000010', 'A+D': '0000010', 'D+M': '1000010', 'M+D': '1000010',
    'D-A': '0010011', 'D-M': '1010011',
    'A-D': '0000111', 'M-D': '1000111',
    'D&A': '0000000', 'A&D': '0000000', 'D&M': '1000000', 'M&D': '1000000',
    'D|A': '0010101', 'A|D': '0010101', 'D|M': '1010101', 'M|D': '1010101',
}
JUMP = {'': '000', 'JGT': '001', 'JEQ': '010', 'JGE': '011',
        'JLT': '100', 'JNE': '101', 'JLE': '110', 'JMP': '111'}

SYMBOLS = {'SP': 0, 'LCL': 1, 'ARG': 2, 'THIS': 3, 'THAT': 4,
           'SCREEN': 16384, 'KBD': 24576}
for i in range(16):
    SYMBOLS['R' + str(i)] = i
PREDEFINED = set(SYMBOLS)


def clean(line):
    """remove comment and all whitespace"""
    line = line.split('//')[0]
    return ''.join(line.split())


def dest_bits(d):
    return ('1' if 'A' in d else '0') + ('1' if 'D' in d else '0') + ('1' if 'M' in d else '0')


def c_instruction(line):
    dest, jump = '', ''
    comp = line
    if '=' in comp:
        dest, comp = comp.split('=', 1)
    if ';' in comp:
        comp, jump = comp.split(';', 1)
    return '111' + COMP[comp] + dest_bits(dest) + JUMP[jump]


def save_symbols(labels, variables, path='symbols.txt'):
    """extra feature (K mod 3 = 0): labels and variables with addresses"""
    with open(path, 'w') as f:
        f.write('Labels (ROM address)\n')
        for name, addr in labels.items():
            f.write('  %s = %d\n' % (name, addr))
        f.write('Variables (RAM address)\n')
        for name, addr in variables.items():
            f.write('  %s = %d\n' % (name, addr))


def assemble(path):
    with open(path) as f:
        raw = f.read().splitlines()

    # ---------- first reading: labels ----------
    symbols = dict(SYMBOLS)
    labels = {}
    code = []                      # (line number, text) of real instructions
    for n, line in enumerate(raw, 1):
        text = clean(line)
        if not text:
            continue
        if text.startswith('('):
            name = text[1:-1]
            symbols[name] = len(code)
            labels[name] = len(code)
        else:
            code.append((n, text))

    # ---------- second reading: translate ----------
    out = []
    variables = {}
    next_var = 16
    for n, text in code:
        if text.startswith('@'):
            sym = text[1:]
            if sym.isdigit():
                value = int(sym)
            else:
                if sym not in symbols:
                    symbols[sym] = next_var
                    variables[sym] = next_var
                    next_var += 1
                value = symbols[sym]
            out.append(format(value, '016b'))
        else:
            out.append(c_instruction(text))

    hack_path = path.rsplit('.', 1)[0] + '.hack'
    with open(hack_path, 'w') as f:
        f.write('\n'.join(out) + '\n')
    save_symbols(labels, variables)
    print('Wrote', hack_path, '-', len(out), 'instructions')


if __name__ == '__main__':
    if len(sys.argv) != 2:
        print('Usage: python assembler.py Prog.asm')
        sys.exit(1)
    assemble(sys.argv[1])
