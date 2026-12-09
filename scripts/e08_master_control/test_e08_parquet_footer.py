import io, unittest, struct
from e08_parquet_footer import exact_range, scan_drive_file, Rejected
class Response:
    def __init__(self,status,headers,data=b''):
        self.status=status; self.headers=headers; self.data=data; self.reads=[]
    def __enter__(self):return self
    def __exit__(self,*a):pass
    def read(self,n):self.reads.append(n);return self.data[:n]
class Opener:
    def __init__(self,*rs):self.rs=iter(rs);self.calls=[]
    def open(self,r,timeout): self.calls.append((r.get_header('Range'),r.get_header('If-match'))); return next(self.rs)
class Test(unittest.TestCase):
    def test_http200_never_read(self):
        import urllib.request
        r=Response(200,{},b'abc')
        with self.assertRaises(Rejected):exact_range(Opener(r),urllib.request.Request('https://example.com'),500,507,508)
        self.assertEqual(r.reads,[])
    def test_malformed_headers_never_read(self):
        import urllib.request
        for override in ({'Content-Range':'bytes 500-508/509'},{'Content-Length':'9'},{'ETag':'W/"123"'},{'Content-Encoding':'gzip'}):
            h={'Content-Range':'bytes 500-507/508','Content-Length':'8','ETag':'"123"',**override}
            r=Response(206,h)
            with self.assertRaises(Rejected):exact_range(Opener(r),urllib.request.Request('https://example.com'),500,507,508)
            self.assertEqual(r.reads,[])
    def test_synthetic_metadata_no_body_read(self):
        import pyarrow as pa,pyarrow.parquet as pq
        b=io.BytesIO(); pq.write_table(pa.table({'x':[1,2,3]}),b)
        raw=b.getvalue(); end=raw[-8:]; n=struct.unpack('<I',end[:4])[0]; total=2*1024*1024
        def resp(first,last,data):return Response(206,{'Content-Range':f'bytes {first}-{last}/{total}','Content-Length':str(len(data)),'ETag':'"123"'},data)
        a=resp(total-8,total-1,end); c=resp(total-8-n,total-1,raw[-8-n:]); a.headers.pop('ETag'); c.headers.pop('ETag'); op=Opener(a,c)
        result=scan_drive_file('fixture',total,'offline',op)
        self.assertEqual((result['rows'],result['columns'],result['http_payload_bytes']),(3,1,n+16))
        self.assertIsNone(op.calls[-1][1])
        self.assertEqual((a.reads,c.reads),([8],[n+8]))
if __name__=='__main__':unittest.main()
