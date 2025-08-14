from cffi import FFI
import logging

ffi = FFI()
ffi.cdef(open('inc/usdr.h').read())
lib = ffi.dlopen("libusdr.so")

def usdr_dmd_create_string(device_name: str = ""):
    device = ffi.new("pdm_dev_t *")
    c_device_name = ffi.new("char[]", device_name.encode('utf-8')) if device_name else ffi.NULL
    res = lib.usdr_dmd_create_string(c_device_name, device)
    if res != 0:
        logging.error(f"Unable to create device: errno {res}")
        return res, None
    return 0, device[0]

def usdr_dmd_close(dev) -> int:
    return lib.usdr_dmd_close(dev)

def usdr_dmd_discovery(filter_str="", buffer_size=4096):
    buffer = ffi.new(f"char[{buffer_size}]")
    c_filter = ffi.new("char[]", filter_str.encode('utf-8'))
    count = lib.usdr_dmd_discovery(c_filter, buffer_size, buffer)
    result = ffi.string(buffer).decode('utf-8')
    return count, result

def usdr_dme_get_u32(dev, path, oval_ptr):
    c_path = ffi.new("char[]", path.encode('utf-8'))
    return lib.usdr_dme_get_u32(dev, c_path, oval_ptr)

def usdr_dme_get_uint(dev, path, oval_ptr):
    c_path = ffi.new("char[]", path.encode('utf-8'))
    return lib.usdr_dme_get_uint(dev, c_path, oval_ptr)

def usdr_dme_get_string(dev, path, oval_ptr):
    c_path = ffi.new("char[]", path.encode('utf-8'))
    return lib.usdr_dme_get_string(dev, c_path, oval_ptr)

def usdr_dme_set_uint(dev, path, val):
    c_path = ffi.new("char[]", path.encode('utf-8'))
    return lib.usdr_dme_set_uint(dev, c_path, val)

def usdr_dme_set_string(dev, path, val):
    c_path = ffi.new("char[]", path.encode('utf-8'))
    c_val = ffi.new("char[]", val.encode('utf-8'))
    return lib.usdr_dme_set_string(dev, c_path, c_val)

def usdr_dme_findsetv_uint(dev, directory, count, pdata):
    c_directory = ffi.new("char[]", directory.encode('utf-8'))
    return lib.usdr_dme_findsetv_uint(dev, c_directory, count, pdata)

def usdr_dmr_rate_set(dev, rate_name, rate):
    c_rate_name = ffi.new("char[]", rate_name.encode('utf-8')) if rate_name else ffi.NULL
    return lib.usdr_dmr_rate_set(dev, c_rate_name, rate)

def usdr_dms_create_ex2(dev, endpoint, fmt, chans, samples, flags, parameters, out_stream):
    c_endpoint = ffi.new("char[]", endpoint.encode('utf-8'))
    c_fmt = ffi.new("char[]", fmt.encode('utf-8'))
    c_params = ffi.new("char[]", parameters.encode('utf-8')) if parameters else ffi.NULL
    # Convert void** to proper stream type pointer
    stream_ptr = ffi.cast("pusdr_dms_t *", out_stream)
    return lib.usdr_dms_create_ex2(dev, c_endpoint, c_fmt, chans, samples, flags, c_params, stream_ptr)

def usdr_dms_info(stream, info):
    return lib.usdr_dms_info(stream, info)

def usdr_dms_op(stream, op, arg):
    return lib.usdr_dms_op(stream, op, arg)

def usdr_dms_sync(dev, synctype, count, streams):
    c_synctype = ffi.new("char[]", synctype.encode('utf-8'))
    # Cast the streams array to pusdr_dms_t**
    stream_ptr = ffi.cast("pusdr_dms_t **", streams)
    return lib.usdr_dms_sync(dev, c_synctype, count, stream_ptr)

def usdr_dms_send_stat(stream, buffers, sample_cnt, ts, timeout, stat):
    return lib.usdr_dms_send_stat(stream, buffers, sample_cnt, ts, timeout, stat)

def usdr_dms_recv(stream, buffers, sample_cnt, rxstat):
    return lib.usdr_dms_recv(stream, buffers, sample_cnt, rxstat)

def usdr_dms_destroy(stream):
    return lib.usdr_dms_destroy(stream)

def usdr_dms_get_fd(stream):
    return lib.usdr_dms_get_fd(stream)

def usdr_dms_set_ready(stream):
    return lib.usdr_dms_set_ready(stream)

def usdr_dmt_get_id(dev, timer, time_type):
    c_timer = ffi.new("char[]", timer.encode('utf-8'))
    return lib.usdr_dmt_get_id(dev, c_timer, time_type)

def usdr_dmt_is_supported(dev, time_type):
    return lib.usdr_dmt_is_supported(dev, time_type)

def usdr_dmt_reset(dev, time_type):
    return lib.usdr_dmt_reset(dev, time_type)

def usdr_dmt_get(dev, time_type, ot):
    return lib.usdr_dmt_get(dev, time_type, ot)

def usdr_dmt_set(dev, time_type, it):
    return lib.usdr_dmt_set(dev, time_type, it)

def usdr_dmt_sync(dev, time_type, sync_event):
    return lib.usdr_dmt_sync(dev, time_type, sync_event)
