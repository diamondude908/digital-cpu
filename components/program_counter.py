prog_len = 0
counter = 0
call_stack = []
max_depth = 16

def get():
    return counter

def increment():
    global counter
    counter += 1

def jump(address):
    global counter
    counter = address

def push_return(address):
    if len(call_stack) >= max_depth:
        raise RuntimeError("Call Stack Overflow")
    call_stack.append(address)

def pop_return():
    if len(call_stack) == 0:
        raise RuntimeError("RET has nothing to return to.")
    return call_stack.pop()