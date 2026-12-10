import programs.program_assets.isa as isa
import global_defs as utils

class Assembler():

    def __init__(self, bit_len, num_reg):
        self.bit_len = bit_len
        self.inst_len = bit_len * 2
        self.num_reg = num_reg
        self.program = []

        self.constants = {}
        self.labels = {}
        self.registers = {}
        self.macros = {}
        for i in range(num_reg):
            self.registers["r" + str(i)] = utils.int_to_bits(i, 4)
            
        functions = ["macro"]

        # Initialize the ISA lists

        self.opcodes = isa.opcodes
        self.psuedos = isa.pseudos

    # Reads the .txt file given by the CPU and 
    # turns it into a list of strings

    def read_file(self, file: str):
        self.constants = {}
        self.labels = {}
        self.macros = {}

        cleaned = []
        with open(file, "r") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                if line[0] == ";":
                    continue
                
                cleaned.append(line)

        expanded = self.expand_macros(cleaned)

        return expanded

    # Formats each line into one continueous instruction of binary digits 

    def format_line(self, parts: list):
        # Format the opcode into binary
        oc = parts[0]
        if oc not in self.opcodes:
            raise SyntaxError(oc + " is not a valid instruction")
        parts[0] = self.opcodes[oc]

        # Format registers and hex into binary

        for i in range(1, len(parts)):

            if parts[i] in self.registers:
                parts[i] = self.registers[parts[i]]

            elif parts[i].startswith("0x"):
                value = int(parts[i], 16)
                if value > 255:
                    raise SyntaxError(str(value) + " is not valid 8 bit number.")
                parts[i] = utils.int_to_bits(value, 8)

        # Puts everything together

        new_line = "".join(parts)
        new_line = new_line.ljust(self.inst_len, "0")

        return new_line

    def cycle_labels(self, list):
        first_cycle = []
        second_cycle = []
        cycle = 1

        for line in list:
            word = line[0]
            new_line = self.resolve_labels(word, line, first_cycle, cycle)
            if new_line:
                first_cycle.append(new_line)

        cycle += 1

        for line in first_cycle:
            word = line[0]
            new_line = self.resolve_labels(word, line, second_cycle, cycle)
            if new_line:
                second_cycle.append(new_line)

        return first_cycle

    def resolve_labels(self, word, line, prog, cycle):

        if cycle == 1:
            if word.endswith(":"):
                if word not in self.labels:
                    name = line[0][:-1]
                    self.labels[name] = len(prog)
                return

            elif word == ".equ":
                name = line[1]
                value = int(line[2], 16)
                self.constants[name] = value
                return
            
            elif word == ".byte":
                for value in line[1:]:
                    pass

            else:
                return line

        elif cycle == 2:
            if line[-1] in self.labels:
                line[-1] = utils.int_to_bits(self.labels[line[-1]], 8)
                return line
            
            elif line[-1] in self.constants:
                line[-1] = utils.int_to_bits(self.constants[line[-1]], 8)
                return line
            
            else:
                return line

    def expand_macros(self, lines):
        body_lines = []
        i = 0
        while i < len(lines):
            parts = lines[i].split()

            if parts[0] == ".macro":
                name = parts[1]
                params = parts[2:]
                macro_lines = []
                i += 1
                while lines[i] != ".endmacro":
                    macro_lines.append(lines[i])
                    i += 1
                self.macros[name] = [params, macro_lines]
            else:
                body_lines.append(lines[i])

            i += 1
        result = []
        for line in body_lines:
            parts = line.split()

            if parts[0] in self.macros:
                current_macro = parts[0]
                params = self.macros[current_macro][0]
                macro_lines = self.macros[current_macro][1]
                args = parts[1:]
                if len(args) != len(params):
                    raise RuntimeError("Macro " + current_macro + " expects " + str(len(params)) + " arguements.") 

                for macro_line in macro_lines:
                    new_parts = []
                    for part in macro_line.split():
                        if part in params:
                            new_parts.append(args[params.index(part)])
                        else:
                            new_parts.append(part)
                    result.append(" ".join(new_parts))
            else:
                result.append(line)

        return result

        
    def expand_psuedos(self, parts):
        if parts[0] not in self.psuedos:
            return [parts]

        if parts[0] in self.psuedos:
            oc = parts[0]
            dest = ""
            src1 = ""
            src2 = ""

            if len(parts) > 1:
                dest = parts[1]
            if len(parts) > 2:
                src1 = parts[2]
            if len(parts) > 3:
                src2 = parts[3]
                
            result = []

            for inst in self.psuedos[oc]:
                new_inst = []

                for part in inst:
                    match part:
                        case "dest":
                             new_inst.append(dest)
                        case "src1":
                            new_inst.append(src1)
                        case "src2":
                            new_inst.append(src2)
                        case "label":
                            new_inst.append(parts[-1])
                        case _:
                            if len(part) == 4:
                                new_inst.append(part)
                            elif part in self.opcodes or part in self.registers:
                                new_inst.append(part)
                            else:
                                raise SyntaxError(part + " is not a valid psudeo-instruction parameter.")
                result.append(new_inst)

            return result

    # Formats each line in the entire program

    def format_program(self, prog):
        # Formats the program into all real instructions
        labels_resolved = []
        expanded = []

        # Expands any pseudos that currently reside in the program
        for line in prog:
            parts = line.split()

            for i in range(1, len(parts)):
                if parts[i].isdigit():
                    int_part = int(parts[i])
                    parts[i] = hex(int_part)
            
            for inst in self.expand_psuedos(parts):
                expanded.append(inst)

        # Resolves any labels that need to be dealt with

        labels_resolved = self.cycle_labels(expanded)

        # Formats every line into binary
        formatted = []

        for inst in labels_resolved:
            formatted.append(self.format_line(inst))
        return formatted



