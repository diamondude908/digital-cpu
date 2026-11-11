
opcodes = {
   "CBK": "0000",
   "ADD": "0001",
   "SUB": "0010",
   "AND": "0011",
   "OR": "0100",
   "XOR": "0101",
   "SFT": "0110",
   "NOT": "0111",
   "DIS": "1000",
   "LD": "1001",
   "LDI": "1010",
   "CMP": "1011",
   "STR": "1100",
   "JMP": "1101",
   "CMP": "1110",
   "HLT": "1111"
}

bin_opcodes = {
    "0000": "CBK",
    "0001": "ADD",
    "0010": "SUB",
    "0011": "AND",
    "0100": "OR",
    "0101": "XOR",
    "0110": "SFT",
    "0111": "NOT",
    "1000": "DIS",
    "1001": "LD",
    "1010": "LDI",
    "1100": "STR",
    "1101": "JMP",
    "1110": "CMP",
    "1111": "HLT"
}

pseudos = {
    # Jump operations

    "JZ": [["JMP", "0001", "label"]],
    "JNZ": [["JMP", "0010", "label"]],
    "JC": [["JMP", "0011", "label"]],
    "JNC": [["JMP", "0100", "label"]],

    # ALU based operations

    "MOVE": [["ADD", "dest", "src1", "r0"]],
    "SHL": [["SFT", "0001", "dest", "src1"]],
    "SHR": [["SFT", "0010", "dest", "src1"]],
    "ADDI": [["LDI", "r15", "src1"], ["ADD", "dest", "dest", "r15"]],
    "INC": [["LDI", "r15", "0x01"], ["ADD", "dest", "dest", "r15"]],
    "DEC": [["LDI", "r15", "0x01"], ["SUB", "dest", "dest", "r15"]],

    # Negative ALU operations

    "NAND": [["AND", "dest", "src1", "src2"], ["NOT", "dest", "dest"]],
    "NOR": [["OR", "dest", "src1", "src2"], ["NOT", "dest", "dest"]],
    "XNOR": [["XOR", "dest", "src1", "src2"], ["NOT", "dest", "dest"]],

    # Display operations

    "DRAW": [["DIS", "0000", "dest", "src1"]],
    "ERASE": [["DIS", "0001", "dest", "src1"]],
    "CLRS": [["DIS", "0010", "r0", "r0"]],
    "FILL": [["DIS", "0011", "r0", "r0"]],

    # Miscellaneous operations

    "NOP": [["ADD", "r0", "r0", "r0"]]
}

char_codes = {

    # Letters

    65: "A", 66: "B", 67: "C", 68: "D", 69: "E", 70: "F", 71: "G",
    72: "H", 73: "I", 74: "J", 75: "K", 76: "L", 77: "M", 78: "N",
    79: "O", 80: "P", 81: "Q", 82: "R", 83: "S", 84: "T", 85: "U",
    86: "V", 87: "W", 88: "X", 89: "Y", 90: "Z",

    # Numbers

    48: "0", 49: "1", 50: "2", 51: "3", 52: "4",
    53: "5", 54: "6", 55: "7", 56: "8", 57: "9",

    # Punctuation/Parentheses

    46: ".", 33: "!", 95: "_", 32: " ",
    40: "(", 41: ")", 91: "[", 93: "]",
    34: "\"", 35: "#", 36: "$", 37: "%", 38: "&", 39: "'",
    42: "*", 43: "+", 44: ",", 45: "-", 47: "/",
    58: ":", 59: ";", 60: "<", 61: "=", 62: ">", 63: "?", 64: "@",
    92: "\\", 94: "^", 96: "`",
    123: "{", 124: "|", 125: "}", 126: "~",

}
