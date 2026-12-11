# Created and owned by Shoukhin.
"""Bounded deterministic reassembly of independently verified chunks."""
import hashlib
import hmac
import re
MAX_BYTES=64*1024*1024
MAX_CHUNKS=65536
MAX_CHUNK_BYTES=4*1024*1024

def digest(data):
    return hashlib.sha256(data).hexdigest()

def count(size,chunk):
    return (size+chunk-1)//chunk

def bounds(size,chunk):
    if type(size) is not int or not 0<=size<=MAX_BYTES:
        raise ValueError("file size outside laboratory limit")
    if type(chunk) is not int or not 1<=chunk<=MAX_CHUNK_BYTES:
        raise ValueError("chunk size outside laboratory limit")
    n=count(size,chunk)
    if n>MAX_CHUNKS:
        raise ValueError("too many chunks")
    return n

def valid_digest(value):
    return isinstance(value,str) and re.fullmatch(r"[0-9a-f]{64}",value) is not None

def build_manifest(data,chunk_size):
    if type(data) is not bytes:
        raise ValueError("immutable bytes required")
    bounds(len(data),chunk_size)
    return {"size":len(data),"chunk_size":chunk_size,"sha256":digest(data),
            "chunks":[digest(data[i:i+chunk_size]) for i in range(0,len(data),chunk_size)]}

class Receiver:
    def __init__(self,manifest):
        if not isinstance(manifest,dict):
            raise ValueError("manifest object required")
        size,chunk=manifest.get("size"),manifest.get("chunk_size")
        n=bounds(size,chunk)
        chunks=manifest.get("chunks")
        whole=manifest.get("sha256")
        if not isinstance(chunks,list) or len(chunks)!=n or not valid_digest(whole) or any(not valid_digest(h) for h in chunks):
            raise ValueError("invalid manifest digests")
        self._size,self._chunk,self._digests,self._whole=size,chunk,tuple(chunks),whole
        self._data={}
        self._received=0

    def accept(self,index,data):
        if type(index) is not int or not 0<=index<len(self._digests):
            raise ValueError("invalid chunk index")
        if type(data) is not bytes:
            raise ValueError("immutable chunk bytes required")
        length=min(self._chunk,self._size-index*self._chunk)
        if len(data)!=length:
            raise ValueError("incorrect chunk length")
        if not hmac.compare_digest(digest(data),self._digests[index]):
            raise ValueError("chunk digest mismatch")
        if index in self._data:
            if self._data[index]!=data:
                raise ValueError("conflicting duplicate")
            return False
        self._data[index]=data
        self._received+=len(data)
        return True

    def progress(self):
        return {"received_chunks":len(self._data),"total_chunks":len(self._digests),
                "received_bytes":self._received,"total_bytes":self._size,
                "complete":len(self._data)==len(self._digests)}

    def missing(self):
        return [i for i in range(len(self._digests)) if i not in self._data]

    def finish(self):
        if not self.progress()["complete"]:
            raise ValueError("transfer incomplete")
        data=b"".join(self._data[i] for i in range(len(self._digests)))
        if len(data)!=self._size or not hmac.compare_digest(digest(data),self._whole):
            raise ValueError("whole-file digest mismatch")
        return data
