// Copyright (c) 2023-2025 Wavelet Lab
// SPDX-License-Identifier: MIT

// File: usdr/dm_dev.h

struct dm_dev;
typedef struct dm_dev dm_dev_t;
typedef dm_dev_t* pdm_dev_t;

int usdr_dmd_create_string(const char* connection_string, pdm_dev_t* odev);
int usdr_dmd_close(pdm_dev_t dev);
int usdr_dmd_discovery(const char* filer_string, unsigned max_buf, char* devlist);

struct dme_param {
    const char* fullpath;
};
typedef struct dme_param dme_param_t;

int usdr_dme_filter(pdm_dev_t dev, const char* pattern, unsigned count, dme_param_t* objs);

int usdr_dme_get_u32(pdm_dev_t dev, const char* path, uint32_t *oval);
int usdr_dme_get_uint(pdm_dev_t dev, const char* path, uint64_t *oval);
int usdr_dme_get_string(pdm_dev_t dev, const char* path, const char** oval);

int usdr_dme_set_uint(pdm_dev_t dev, const char* path, uint64_t val);
int usdr_dme_set_string(pdm_dev_t dev, const char* path, const char* val);


struct dme_findsetv_data {
    const char* name;
    uint64_t value;
    bool ignore;
    bool stopOnFail;
};

int usdr_dme_findsetv_uint(pdm_dev_t dev, const char* directory, unsigned count,
                           const struct dme_findsetv_data* pdata);

// File: dm_dev.h

int usdr_dmr_rate_set(pdm_dev_t dev, const char* rate_name, unsigned rate);

// File: dm_time.h

enum dm_time_types {
    DMT_GLOBAL = 0, ///< Device hw global timer (internal ticks)
    DMT_REALTIME = 1, ///< Realtime timer with nanoseconds precision
};

typedef uint64_t dm_time_t;

int usdr_dmt_get_id(pdm_dev_t dev, const char *timer, unsigned* time_type);

int usdr_dmt_is_supported(pdm_dev_t dev, unsigned time_type);

int usdr_dmt_reset(pdm_dev_t dev, unsigned time_type);

int usdr_dmt_get(pdm_dev_t dev, unsigned time_type, dm_time_t* ot);
int usdr_dmt_set(pdm_dev_t dev, unsigned time_type, dm_time_t it);

int usdr_dmt_sync(pdm_dev_t dev, unsigned time_type, unsigned sync_event);

/// Issue timed operation
int usdr_dmt_op(pdm_dev_t dev, unsigned time_type, dm_time_t time, ...);

// File: dm_stream.h

struct usdr_dms;
typedef struct usdr_dms usdr_dms_t;
typedef usdr_dms_t* pusdr_dms_t;

enum usdr_dms_dir {
    USDR_DMS_TX,
    USDR_DMS_RX,
};

struct usdr_dms_nfo {
    unsigned type;
    unsigned channels;
    unsigned pktbszie; // packet size in bytes for each channel
    unsigned pktsyms;  // packet size in symbols for each channel
    unsigned totsamptick; // number of all samples in all channels for one time tick
    unsigned burst_count; // bursts in packet
};
typedef struct usdr_dms_nfo usdr_dms_nfo_t;

struct usdr_dms_stat {
    uint64_t wire_bytes;
    uint64_t host_bytes;
    uint64_t total_symbols;
    uint64_t symbols_lost;  // Underrun overrun
    uint64_t spurios_op;
};

struct usdr_channel_info {
    unsigned count;
    unsigned flags;

    const char** phys_names;
    unsigned* phys_nums;
};
typedef struct usdr_channel_info usdr_channel_info_t;

// Bit mask of logical channels in use in the stream
typedef uint64_t logical_ch_msk_t;

// HOST_FORMAT@WIRE_FORMAT
// string stream format  cf32@ci16;2;default

int usdr_dms_create(pdm_dev_t device,
                    const char* sobj,
                    const char* dformat,
                    logical_ch_msk_t channels,
                    unsigned pktsyms,
                    pusdr_dms_t* outu);

enum {
    DMS_FLAG_NEED_FD = 1,
};
int usdr_dms_create_ex(pdm_dev_t device,
                       const char* sobj,
                       const char* dformat,
                       logical_ch_msk_t channels,
                       unsigned pktsyms,
                       unsigned flags,
                       pusdr_dms_t* outu);


int usdr_dms_create_ex2(pdm_dev_t device,
                        const char* sobj,
                        const char* dformat,
                        const usdr_channel_info_t* channels,
                        unsigned pktsyms,
                        unsigned flags,
                        const char* parameters,
                        pusdr_dms_t* outu);

struct usdr_dms_frame_nfo {
    dm_time_t time;
    unsigned samples;
};

struct usdr_dms_recv_nfo {
    dm_time_t fsymtime;
    unsigned totsyms; // Number of valid samples in the buffers
    unsigned totlost; // Number of lost samples in the frame
    unsigned max_parts;
    uint64_t extra;
    struct usdr_dms_frame_nfo parts[0];
};
typedef struct usdr_dms_recv_nfo usdr_dms_recv_nfo_t;

struct usdr_dms_send_stat {
    dm_time_t lhwtime;
    dm_time_t opkttime;
    unsigned ktime;
    unsigned underruns;

    uint8_t fifo_used; // 0 -- EMPTY; 255 -- FULL
    uint8_t reserved[3];

};
typedef struct usdr_dms_send_stat usdr_dms_send_stat_t;

//
int usdr_dms_recv(pusdr_dms_t stream,
                  void **stream_buffs,
                  unsigned timeout_ms,
                  usdr_dms_recv_nfo_t *nfo);

int usdr_dms_send(pusdr_dms_t stream,
                  const void **stream_buffs,
                  unsigned samples,
                  dm_time_t timestamp,
                  unsigned timeout);

int usdr_dms_send_stat(pusdr_dms_t stream,
                       const void **stream_buffs,
                       unsigned samples,
                       dm_time_t timestamp,
                       unsigned timeout,
                       usdr_dms_send_stat_t* stat);

int usdr_dms_destroy(pusdr_dms_t stream);

int usdr_dms_info(pusdr_dms_t stream, usdr_dms_nfo_t* nfo);

// get fd for poll() like operation
int usdr_dms_get_fd(pusdr_dms_t stream);

int usdr_dms_set_ready(pusdr_dms_t stream);

// none   - no syncing beetween streams
// all    - sync between all active streams
// extall - sync between all active streams on extrenal sync event (onepps)
//
// this function should be called after all calls of usdr_dms_create() but before usdr_dms_op()
int usdr_dms_sync(pdm_dev_t device,
                  const char* synctype,
                  unsigned scount,
                  pusdr_dms_t *pstream);

enum usdr_dms_op_types {
    USDR_DMS_START,
    USDR_DMS_STOP,
    USDR_DMS_START_AT,
    USDR_DMS_STOP_AT,
};

/// Stream operation function
int usdr_dms_op(pusdr_dms_t stream,
                unsigned command,
                dm_time_t tm);

