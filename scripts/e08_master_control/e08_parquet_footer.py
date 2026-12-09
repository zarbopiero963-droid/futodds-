"""Bounded two-range Drive Parquet metadata reader, no body read before header acceptance."""
import hashlib, io, re, struct, urllib.error, urllib.request

class Rejected(Exception): pass
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kw): return None

def exact_range(opener, request, first, last, total, expected_tag=None, timeout=10, *, require_tag=True):
    if not 0 <= first <= last < total or last-first+1 > 128*1024:
        raise Rejected('invalid bounded range')
    request.add_header('Range',f'bytes={first}-{last}')
    request.add_header('Accept-Encoding','identity')
    if expected_tag: request.add_header('If-Match',expected_tag)
    try: resp=opener.open(request,timeout=timeout)
    except urllib.error.HTTPError as ex:
        # Never consume or print an error body (including 3xx redirects).
        ex.close()
        raise Rejected(f'http_{ex.code}') from None
    with resp:
        if resp.status!=206: raise Rejected(f'unexpected_http_{resp.status}')
        if resp.headers.get('Content-Range')!=f'bytes {first}-{last}/{total}':
            raise Rejected('content_range_mismatch')
        if resp.headers.get('Content-Encoding','identity').lower()!='identity':
            raise Rejected('encoded_response')
        length=last-first+1
        if resp.headers.get('Content-Length')!=str(length):
            raise Rejected('length_mismatch')
        tag=resp.headers.get('ETag')
        if expected_tag and tag!=expected_tag: raise Rejected('revision_mismatch')
        if require_tag and (not tag or not re.fullmatch(r'"[^"\r\n]+"',tag)):
            raise Rejected('missing_strong_entity_tag')
        data=resp.read(length)
        if len(data)!=length: raise Rejected('short_read')
        return data,tag

def scan_drive_file(file_id,total,token,opener=None,limit=65536):
    if not re.fullmatch(r'[A-Za-z0-9_-]+',file_id): raise Rejected('invalid file id')
    if not 8<limit<=65536 or total<1024*1024:
        raise Rejected('invalid size: refuses ranges near whole-file')
    if not token or not re.fullmatch(r'[A-Za-z0-9._~+/-]+=*',token):
        raise Rejected('existing readonly token required')
    if opener is None: opener=urllib.request.build_opener(NoRedirect(),urllib.request.ProxyHandler({}))
    def query():
        return urllib.request.Request(
          f'https://www.googleapis.com/drive/v3/files/{file_id}?alt=media&supportsAllDrives=true',
          headers={'Authorization':'Bearer '+token},method='GET')
    tail,_=exact_range(opener,query(),total-8,total-1,total,require_tag=False)
    size=struct.unpack('<I',tail[:4])[0]
    if tail[4:]!=b'PAR1' or not 1<=size<=limit-8 or total-8-size<4:
        raise Rejected('unsupported or oversized Parquet footer')
    footer,_=exact_range(opener,query(),total-8-size,total-1,total,require_tag=False)
    if footer[-8:]!=tail: raise Rejected("trailer_changed")
    content=footer[:-8]
    import pyarrow.parquet as pq
    try:
        # Parquet metadata parser reads only serialized footer; no raw row decode.
        meta=pq.ParquetFile(io.BytesIO(b'PAR1'+content+tail),
                              thrift_string_size_limit=128*1024,thrift_container_size_limit=50000).metadata
    except Exception: raise Rejected('metadata_parser_rejected') from None
    fields=[{'path':meta.schema.column(k).path,
             'physical_type':meta.schema.column(k).physical_type}
            for k in range(meta.num_columns)]
    return dict(status='FOOTER_ONLY',object_bytes=total,http_payload_bytes=size+16,
        footer_sha256=hashlib.sha256(content+tail).hexdigest(),
        rows=meta.num_rows,row_groups=meta.num_row_groups,columns=meta.num_columns,
        schema=fields)
