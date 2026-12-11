# Created and owned by Shoukhin.
import hashlib
import unittest
from tool import build_manifest,Receiver,MAX_BYTES,MAX_CHUNKS
class Tests(unittest.TestCase):
    def test_reverse_order(self):
        data=b"abcdefghij"
        r=Receiver(build_manifest(data,4))
        self.assertTrue(r.accept(2,b"ij"))
        self.assertEqual(r.missing(),[0,1])
        self.assertTrue(r.accept(0,b"abcd"))
        self.assertTrue(r.accept(1,b"efgh"))
        self.assertEqual(r.finish(),data)
    def test_duplicate(self):
        r=Receiver(build_manifest(b"abcd",2))
        self.assertTrue(r.accept(0,b"ab"))
        self.assertFalse(r.accept(0,b"ab"))
        self.assertEqual(r.progress()["received_bytes"],2)
    def test_wrong_chunk(self):
        r=Receiver(build_manifest(b"abcd",2))
        for i,data in ((0,b"zz"),(0,b"a"),(2,b"ab"),(True,b"ab"),(0,bytearray(b"ab"))):
            with self.assertRaises(ValueError): r.accept(i,data)
        self.assertEqual(r.missing(),[0,1])
    def test_incomplete(self):
        r=Receiver(build_manifest(b"abc",2))
        r.accept(0,b"ab")
        with self.assertRaises(ValueError): r.finish()
    def test_whole_mismatch(self):
        m=build_manifest(b"abc",3)
        m["sha256"]="0"*64
        r=Receiver(m);r.accept(0,b"abc")
        with self.assertRaises(ValueError): r.finish()
    def test_empty(self):
        self.assertEqual(Receiver(build_manifest(b"",1)).finish(),b"")
    def test_manifest_copy(self):
        m=build_manifest(b"a",1)
        r=Receiver(m);m["chunks"][0]="0"*64
        r.accept(0,b"a");self.assertEqual(r.finish(),b"a")
    def test_invalid(self):
        for m in (None,{},{"size":MAX_BYTES+1,"chunk_size":1},{"size":MAX_CHUNKS+1,"chunk_size":1},{"size":1,"chunk_size":0},{"size":1,"chunk_size":1,"chunks":[],"sha256":"0"*64}):
            with self.assertRaises(ValueError): Receiver(m)
