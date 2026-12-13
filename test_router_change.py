import pytest
from router_change import execute, fingerprint

class Router:
    value = 'original'
    def snapshot(self): return 'description '+self.value
    def description(self): return self.value
    def set_description(self, value): self.value=value

def test_approval():
    r=Router()
    with pytest.raises(PermissionError): execute(r,fingerprint(r.snapshot()),False,'new',lambda:True)
    assert r.value=='original'

def test_stale():
    r=Router()
    with pytest.raises(RuntimeError): execute(r,'stale',True,'new',lambda:True)
    assert r.value=='original'

def test_success():
    r=Router()
    assert execute(r,fingerprint(r.snapshot()),True,'new',lambda:True)['status']=='applied'
    assert r.value=='new'

def test_rollback():
    r=Router(); old=fingerprint(r.snapshot())
    out=execute(r,old,True,'new',lambda:False)
    assert out['status']=='rolled_back' and out['after']==old

def test_reject_input():
    r=Router()
    with pytest.raises(ValueError): execute(r,fingerprint(r.snapshot()),True,'bad\ncommand',lambda:True)

def test_failed_rollback():
    class Broken(Router):
        def set_description(self,value):
            if value=='original': raise OSError('failed')
            super().set_description(value)
    r=Broken()
    with pytest.raises(RuntimeError,match='manual intervention'): execute(r,fingerprint(r.snapshot()),True,'new',lambda:False)
