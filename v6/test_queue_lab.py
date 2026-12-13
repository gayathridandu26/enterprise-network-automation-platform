import pytest
from cryptography.fernet import Fernet, InvalidToken
from v6.queue_lab import encrypt,decrypt,result

def test_roundtrip():
    key=Fernet.generate_key(); text='hostname lab\nsecret example'
    token=encrypt(text,key); assert text not in token; assert decrypt(token,key)==text

def test_wrong_key():
    with pytest.raises(InvalidToken): decrypt(encrypt('lab',Fernet.generate_key()),Fernet.generate_key())

def test_tamper():
    key=Fernet.generate_key(); token=encrypt('lab',key)
    with pytest.raises(InvalidToken): decrypt(('A' if token[0]!='A' else 'B')+token[1:],key)

def test_policy():
    assert not result('hostname lab')['compliant']
    assert result('ip ssh version 2\n transport input ssh\nntp server 192.0.2.1\nlogging host 192.0.2.2\naaa new-model')['compliant']
