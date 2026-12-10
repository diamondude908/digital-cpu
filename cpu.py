import components.memory as Memory
from programs.program_assets.assembler import Assembler
import global_defs as utils
import components.program_counter as Pc
import components.register_file as RegFile
from components.alu import ALU
from components.display import Display
import programs.program_assets.isa as isa

# CPU class

class CPU():

    def __init__(self, bit_len, num_reg, cells_per_bank, display_width, display_height, char_scale):

        # TOGGLE DEBUG MODE 
        
        self.debug = False

        # Initialize bit information and registers
        
        self.bit_len = bit_len
        self.field_len = bit_len // 2
        self.num_registers = num_reg
        self.memory = Memory
        self.memory.init(bit_len, cells_per_bank, num_reg, display_width, display_height)

        # Initialize all components

        self.pc = Pc
        self.utils = utils
        self.alu = ALU(bit_len)
        self.reg_file = RegFile
        self.reg_file.init(self.num_registers, bit_len)
        self.display = Display(char_scale)

        # Initialize all program-related information

        self.halted = False
        self.cycles = 0
        self.flags = {
            "Z": False,
            "C": False
        }
        self.program = []
        self.assembler = Assembler(bit_len, num_reg)
        self.jump_num = 0

        # Initialize all opcodes from binary

        self.bin_opcodes = isa.bin_opcodes


    # The function that executes all instructions from the program

    def assemble_program(self, program):
        assemble = self.assembler

        unassembled = assemble.read_file(program)
        self.program = assemble.format_program(unassembled)
        self.pc.prog_len = len(self.program)
        
    # This assembles an instuction from a 16 bit double instruction
    # to four parts that are returned to the step function.
    # For example, "0001011000111010" becomes ["ADD", "0110", "0011", "1010"]

    def assemble_instruction(self, inst):
        size = len(inst) // 4
        parts = [inst[i * size:(i + 1) * size] for i in range(4)]

        oc = parts[0]
        if oc in self.bin_opcodes:
            parts[0] = self.bin_opcodes[oc]

        opcode = parts[0]
        dest = parts[1]
        src1 = parts[2]
        src2 = parts[3]

        return opcode, dest, src1, src2

    # This matches each of the arguements including the opcode, dest,
    # and sources to their proper instuction and runs the related component.


    def execute_instruction(self, opcode, dest, src1, src2):
        self.cycles += 1
        result = None
        flags = None

        reg_dest = self.reg_file.read(dest)
        reg_a = self.reg_file.read(src1)
        reg_b = self.reg_file.read(src2)
        int_reg_a = self.utils.bits_to_int(reg_a)
        int_reg_b = self.utils.bits_to_int(reg_b)

        src = self.utils.binary(src1 + src2)
        mem_dest = self.utils.binary(dest + src1)

        # This is only used in the JMP case
        int_dest = self.utils.bits_to_int(dest)

        match opcode:
            case "CBK":
                self.memory.change_bank(dest)

            case "ADD" | "SUB" | "AND" | "OR" | "XOR" | "NOT": 
                result, flags = self.alu.operate(opcode, dest, reg_a, reg_b)

            case "SFT": 
                result, flags = self.alu.operate("SFT", dest, src1, reg_b)

            case "DIS":

                match dest:
                    case "0000":
                        self.display.draw_pixel(int_reg_b, int_reg_a, 1)
                    case "0001": 
                        self.display.draw_pixel(int_reg_b, int_reg_a, 0)
                    case "0010": 
                        self.display.clear()
                    case "0011":
                        self.display.fill_screen()
                    case _:
                        RuntimeError(dest + " is not a valid display mode.")
            
            case "LD":
                mem_val = self.memory.read(src)
                self.reg_file.operate("LDI", dest, mem_val)
                print("Loaded: " + self.utils.display_bin(mem_val))

            case "LDI": 
                result = self.reg_file.operate("LDI", dest, src)

            case "CMP":
                _, flags = self.alu.operate("CMP", src2, reg_dest, reg_a)
                
            case "STR": 
                self.memory.write(mem_dest, reg_b)

            case "JMP":
                jump_to = None
                jump_conditions = {
                    "0000": True,
                    "0001": self.flags["Z"],
                    "0010": not self.flags["Z"],
                    "0011": self.flags["C"],
                    "0100": not self.flags["C"],
                    "0101": False,
                    "0110": False
                }

                if dest == "0101":
                    self.pc.push_return(self.pc.counter + 1)
                    jump_to = int(src1 + src2, 2)
                elif dest == "0110":
                    jump_to = self.pc.pop_return()
            
                if jump_conditions[dest]:
                    jump_to = int(src1 + src2, 2)

                if jump_to is not None:
                    self.pc.jump(jump_to -1)
                    
            case "HLT":
                self.halted = True

            case _:
                raise SyntaxError(opcode + " is not a real opcode.")

        if flags is not None:
            self.flags = flags
        
        display_result = self.utils.display_bin(result)
        display_result = opcode + ": " + display_result
        return display_result

    # Takes the PC one step further into the program every time this
    # is called, and it executes the instruction at each step.

    def step(self):
        count = self.pc.counter

        op, dest, src1, src2 = self.assemble_instruction(self.program[count])

        out = self.execute_instruction(op, dest, src1, src2)
        if out and self.debug:
            print(out)
        self.pc.increment()

    # The function that runs the entire program

    def run(self):
        while self.pc.counter < self.pc.prog_len and not self.halted:
            self.step()
            #if self.limit_cycles(200):
                #break
        else:
            print("Program finished in " + str(self.cycles) + " cycles!")


    def limit_cycles(self, cycles):
        if self.cycles > cycles:
            print("Program exceeded 200 cycles.")
            return True
        return False

    def reset(self):
        self.halted = False
        self.flags = {"Z": False, "C": False}
        self.cycles = 0
        self.pc.counter = 0
        self.reg_file.init(self.num_registers, self.bit_len)




    