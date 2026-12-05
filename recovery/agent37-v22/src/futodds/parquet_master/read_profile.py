"""Small serial Arrow batches for the recovered 2-vCPU / 4-GiB worker.

Metadata is a sizing hint, not a hard memory guarantee for compressed pages.
Exact value, row, and science checks still operate on all admitted rows.
"""
from pathlib import Path

import pyarrow.parquet as pq

RAW_MAX_ROWS=128
PRODUCT_MAX_ROWS=2048
DEFAULT_BATCH_BYTES=4*1024*1024


def open_parquet(path: Path):
    return pq.ParquetFile(path,pre_buffer=False,memory_map=False)


def batch_rows(group_rows,group_bytes,*,max_rows=RAW_MAX_ROWS,target_bytes=DEFAULT_BATCH_BYTES):
    if (type(group_rows) is not int or group_rows<0 or type(group_bytes) is not int or group_bytes<0
            or type(max_rows) is not int or max_rows<1 or type(target_bytes) is not int or target_bytes<1):
        raise ValueError("Invalid byte estimate or batch limits")
    estimate=max(1,(group_bytes+max(group_rows,1)-1)//max(group_rows,1))
    return max(1,min(max_rows,target_bytes//estimate))


def serial_batches(pf,*,columns=None,max_rows=RAW_MAX_ROWS,target_bytes=DEFAULT_BATCH_BYTES,limit=None,start=0):
    """Preserve physical row-group order and skip a committed source prefix."""
    if limit is not None and (type(limit) is not int or limit<0):
        raise ValueError("Invalid sample limit")
    if type(start) is not int or not 0<=start<=pf.metadata.num_rows:
        raise ValueError("Invalid completed source offset")
    for idx in range(pf.num_row_groups):
        if limit==0:
            return
        group=pf.metadata.row_group(idx)
        if start>=group.num_rows:
            start-=group.num_rows
            continue
        target=target_bytes() if callable(target_bytes) else target_bytes
        cap=batch_rows(group.num_rows,group.total_byte_size,max_rows=max_rows,target_bytes=target)
        if limit is not None:
            cap=min(cap,limit)
        for batch in pf.iter_batches(batch_size=cap,row_groups=[idx],columns=columns,use_threads=False):
            if start:
                skipped=min(start,batch.num_rows)
                batch=batch.slice(skipped)
                start-=skipped
                if not batch.num_rows:
                    continue
            if limit is not None:
                if limit==0:
                    return
                batch=batch.slice(0,min(batch.num_rows,limit))
                limit-=batch.num_rows
            yield batch
