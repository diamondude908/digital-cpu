import threading
from cpu import CPU

bit_len = 8
num_reg = 16
cells = 256
display_width = 128
display_height = 128
font_scale = 1

cpu = CPU(bit_len, num_reg, cells, display_width, display_height, font_scale)

version = "beta 2.0"

os_message = "Running: EthanOS, ver. " + version
res_message = "Current Resolution: " + str(display_width) + "x" + str(display_height)

cpu.display.push_text(os_message)
cpu.display.push_text(res_message)
cpu.display.line_chars = []

commands = ["exit", "run", "read"]

def run_program(program):
    prog = "programs/" + program
    cpu.assemble_program(prog)
    cpu.run()

def shell_loop():
    while True:
        #console_input = input(">>> ").lower()
        print("Awaiting command from the display...")
        command = cpu.display.command_queue.get()
        command = command.lower()
        parts = command.split()
        command = parts[0]
        arg = None

        if len(parts) > 1:
            arg = parts[1]

        if command in commands:
            match command:
                case "exit":
                    cpu.display.running = False
                    break
                case "run":
                    cpu.display.clear()
                    cpu.display.cursor_on = False
                    run_program(arg)
                    
                case "read":
                    print(cpu.reg_file.read(arg))

        while not cpu.display.escape_pressed:
            pass
        cpu.display.escape_pressed = False
        cpu.reset()
        cpu.display.push_text("Type 'exit' to leave the console.")

shell_thread = threading.Thread(target=shell_loop, daemon=True)
shell_thread.start()

print("Starting display...")
cpu.display.run_window()
    