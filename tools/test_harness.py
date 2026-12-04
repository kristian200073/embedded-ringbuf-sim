import ctypes
import os
import platform
from pathlib import Path

CAPACITY = 64

class RingBufferStruct(ctypes.Structure):
    _fields_ = [
        ("buffer", ctypes.c_uint8 * CAPACITY),
        ("head", ctypes.c_size_t),
        ("tail", ctypes.c_size_t),
        ("count", ctypes.c_size_t),
        ("state", ctypes.c_int),
        ("overflow_count", ctypes.c_uint32),
    ]

STATE_NAMES = {
    0: "RB_STATE_IDLE",
    1: "RB_STATE_RECEIVING",
    2: "RB_STATE_FULL",
    3: "RB_STATE_OVERFLOW_ERROR",
}

def load_library():
    ext = "dylib" if platform.system() == "Darwin" else "so"
    lib_path = Path(__file__).resolve().parent.parent / "build" / f"libringbuf.{ext}"
    if not lib_path.exists():
        raise FileNotFoundError(f"Library not found at {lib_path}. Run 'make all' first.")
    lib = ctypes.CDLL(str(lib_path))
    lib.rb_init.argtypes = [ctypes.POINTER(RingBufferStruct)]
    lib.rb_push.argtypes = [ctypes.POINTER(RingBufferStruct), ctypes.c_uint8]
    lib.rb_push.restype = ctypes.c_bool
    lib.rb_pop.argtypes = [ctypes.POINTER(RingBufferStruct), ctypes.POINTER(ctypes.c_uint8)]
    lib.rb_pop.restype = ctypes.c_bool
    lib.rb_clear_error.argtypes = [ctypes.POINTER(RingBufferStruct)]
    return lib

def run_simulation():
    lib = load_library()
    rb = RingBufferStruct()
    lib.rb_init(ctypes.byref(rb))
    print(f"[INIT] State: {STATE_NAMES[rb.state]}, Count: {rb.count}")

    # Inject 64 bytes to fill the buffer
    for i in range(CAPACITY):
        assert lib.rb_push(ctypes.byref(rb), i & 0xFF)
    print(f"[FILLED] State: {STATE_NAMES[rb.state]}, Count: {rb.count}")

    # Inject 1 extra byte to trigger overflow state
    pushed = lib.rb_push(ctypes.byref(rb), 0xAA)
    assert not pushed
    print(f"[OVERFLOW] State: {STATE_NAMES[rb.state]}, Overflows: {rb.overflow_count}")

    # Clear error and drain 10 bytes
    lib.rb_clear_error(ctypes.byref(rb))
    out = ctypes.c_uint8()
    for _ in range(10):
        assert lib.rb_pop(ctypes.byref(rb), ctypes.byref(out))
    print(f"[DRAINED 10] State: {STATE_NAMES[rb.state]}, Count: {rb.count}")

if __name__ == "__main__":
    run_simulation()
