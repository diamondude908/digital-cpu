
def binary(value):
    return [c == "1" for c in value]

def one_bin(value):
    return value == "1"

def display_bin(bits):
    if bits is None:
        return ""
    return "".join("1" if bit else "0" for bit in bits)

def bits_to_int(bits) -> int:
    value = 0
    for bit in bits:
        value = (value << 1) | int(bit)
    return value

def int_to_bits(int, len):
    if len == 4:
        return format(int, "04b")
    elif len == 8:
        return format(int, "08b")
    else:
        print(str(len) + " is not a valid bit len for int conversion.")
        return