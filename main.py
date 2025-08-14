import logging
import signal
import math
from time import sleep
import usdrlib

# Global variables
s_stop = False

def on_stop(signo, frame):
    global s_stop
    if s_stop:
        exit(1)
    s_stop = True

def generate_sine_samples(count: int, phase: float, delta_phase: float, gain: float) -> list:
    samples = []
    current_phase = phase

    for _ in range(count):
        i = -gain * math.sin(2 * math.pi * current_phase)
        q = gain * math.cos(2 * math.pi * current_phase)

        # Convert to int16
        i_int = int(i * 32767)
        q_int = int(q * 32767)

        samples.extend([i_int, q_int])

        current_phase += delta_phase
        if current_phase > 1.0:
            current_phase -= 1.0
        elif current_phase < -1.0:
            current_phase += 1.0

    return samples

if __name__ == "__main__":
    signal.signal(signal.SIGINT, on_stop)

    # Configuration
    rate = 50_000_000  # 50 MHz
    samples_count = 4096
    fmt = "ci16"
    gain = 1.0  # 0 dBFS
    start_phase = 0.0
    delta_phase = 0.333333  # Will result in freq = sample_rate * delta_phase

    # Create device
    dev = usdrlib.usdr_dmd_create_string()[1]
    if not dev:
        logging.error("Failed to create device")
        exit(1)

    # Set sample rate
    res = usdrlib.usdr_dmr_rate_set(dev, "", rate)
    if res:
        logging.error(f"Failed to set sample rate: {res}")
        usdrlib.usdr_dmd_close(dev)
        exit(1)

    # Create TX stream
    tx_stream = usdrlib.ffi.new("pusdr_dms_t *")
    endpoint = "/ll/stx/0"

    # Create channel info structure
    chan_info = usdrlib.ffi.new("struct usdr_channel_info *")
    chan_info.count = 1
    chan_info.flags = 0
    chan_info.phys_names = usdrlib.ffi.NULL
    chan_nums = usdrlib.ffi.new("unsigned int[]", [0])
    chan_info.phys_nums = chan_nums

    # Create TX stream with proper parameters
    res = usdrlib.usdr_dms_create_ex2(dev, endpoint, fmt, chan_info, samples_count, 0, None, tx_stream)
    if res:
        logging.error(f"Failed to create TX stream: {res}")
        usdrlib.usdr_dmd_close(dev)
        exit(1)

    # Get stream info
    stream_info = usdrlib.ffi.new("struct usdr_dms_nfo *")
    res = usdrlib.usdr_dms_info(tx_stream[0], stream_info)
    if res:
        logging.error(f"Failed to get stream info: {res}")
        usdrlib.usdr_dms_destroy(tx_stream[0])
        usdrlib.usdr_dmd_close(dev)
        exit(1)

    # Start streaming
    res = usdrlib.usdr_dms_op(tx_stream[0], 1, 0)  # USDR_DMS_START = 1
    if res:
        logging.error(f"Failed to start stream: {res}")
        usdrlib.usdr_dms_destroy(tx_stream[0])
        usdrlib.usdr_dmd_close(dev)
        exit(1)

    # # Sync streams - create array of stream pointers properly
    # streams_array = usdrlib.ffi.new("pusdr_dms_t *")  # Array of stream pointers
    # streams_array[0] = tx_stream[0]  # Assign the stream pointer
    # streams_ptr = usdrlib.ffi.cast("pusdr_dms_t *", streams_array)  # Cast to proper pointer type
    # res = usdrlib.usdr_dms_sync(dev, "none", 1, streams_ptr)
    # if res:
    #     logging.error(f"Failed to sync streams: {res}")
    #     usdrlib.usdr_dms_destroy(tx_stream[0])
    #     usdrlib.usdr_dmd_close(dev)
    #     exit(1)

    # Main transmission loop
    timestamp = samples_count
    while not s_stop:
        # Generate sine wave samples
        samples = generate_sine_samples(samples_count, start_phase, delta_phase, gain)

        # Prepare buffer
        tx_buffer = usdrlib.ffi.new("int16_t[]", samples)
        buffers = usdrlib.ffi.new("void *[]", [tx_buffer])

        # Send samples with proper timeout parameter
        tx_stat = usdrlib.ffi.new("struct usdr_dms_send_stat *")
        res = usdrlib.usdr_dms_send_stat(tx_stream[0], buffers, samples_count, timestamp, 32250, tx_stat)
        if res:
            logging.error(f"Failed to send samples: {res}")
            break

        # Check status
        if tx_stat.underruns > 0:
            logging.warning(f"TX underruns: {tx_stat.underruns}, FIFO used: {tx_stat.fifo_used}%")

        timestamp += samples_count
        sleep(0.001)  # Small delay to prevent CPU overload

    # Cleanup
    usdrlib.usdr_dms_destroy(tx_stream[0])
    usdrlib.usdr_dmd_close(dev)
