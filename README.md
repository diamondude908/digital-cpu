This is my digital CPU project that I have been working on for the last few months. As far as I'm aware, this CPU should theoretically be able to run most programs, although there are a few quirks.
If you want to write a program for this CPU, I would be wary that the screen currently doesn't have any protections against going off the edges of the screen when in the console, so keep that in mind. Also, there is no way to detect input while programs are running yet, so keep that in mind as well.
The CPU has its own instruction set and Assembly Language that I created. The following is how to use the assembly code:

- There are 16 registers, each referenced in the form "rX", X being the register number. r0 and r15 are reserved for specific uses, which are as the zero register and the register that all pseudo-instructions use to carry out their respective duties.
- The memory consists of 4,096 cells, with 16 memory banks each comprising of 256 cells. A cell is referenced by an 8 bit number, and a bank as a 4 bit number.

The instruction set is as follows:
- 0000: CBK (Change Bank). This simply changes the bank to the given 4 bit parameter.
- 0001: ADD. The three given parameters (dest, src1, src2) are given as registers, and src1 is added to src2, which gives the value to dest.
- 0010: SUB (Subtract). Same as add, but src2 is subtracted from src1.
- 0011: AND. Bitwise AND operation, uses parameters (dest, src1, src2).
- 0100: OR. Bitwise OR operation, uses parameters (dest, src1, src2).
- 0101: XOR. Bitwise OR operation, uses parameters (dest, src1, src2).
- 0110: SFT (Shift). Takes parameters (mode, dest, a). Shifts the value of a by one in the direction given by mode (0001 = left, 0010 = right).
- 0111: NOT. Bitwise NOT operation, inverts the value of the given number and write it to dest.
- 1000: DIS (Display). Takes parameters (mode, x, y). Plots a point at the given location of x and y, unless the value of mode specifies otherwise. The modes are as follows: (0000: Draw, 0001: Erase, 0010: Clear Screen, 0011: Fill Screen).
- 1001: LD
- 1001: LDI (Load Immediate). Takes 3 parameters (dest, src). Writes
