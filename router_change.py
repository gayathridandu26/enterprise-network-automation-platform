"""Restricted FRR lab change transaction. Never targets external devices."""
import hashlib
import re
import subprocess
import time


def fingerprint(config):
    return hashlib.sha256(config.encode()).hexdigest()


class LabRouter:
    def command(self, *commands):
        args = ['docker', 'compose', '-f', 'compose.enterprise.yaml', 'exec', '-T', 'router', 'vtysh']
        for command in commands:
            args += ['-c', command]
        return subprocess.run(args, check=True, capture_output=True, text=True, timeout=20).stdout

    def snapshot(self):
        return self.command('show running-config')

    def description(self):
        match = re.search(r'^interface eth0\s*\n((?:[ \t].*\n)*)', self.snapshot(), re.M)
        if not match:
            raise RuntimeError('Expected lab interface not found')
        desc = re.search(r'^\s+description (.+)$', match.group(1), re.M)
        return desc.group(1).strip() if desc else None

    def set_description(self, value):
        if value is not None and not re.fullmatch(r'[A-Za-z0-9_-]{1,64}', value):
            raise ValueError('Invalid lab description')
        self.command('configure terminal', 'interface eth0', 'description '+value if value else 'no description')


def execute(router, expected_hash, approved, target, verify):
    if approved is not True:
        raise PermissionError('Explicit lab approval required')
    if not re.fullmatch(r'[A-Za-z0-9_-]{1,64}', target):
        raise ValueError('Invalid lab description')
    before = router.snapshot()
    if fingerprint(before) != expected_hash:
        raise RuntimeError('Stale configuration; collect again')
    old = router.description()
    if fingerprint(router.snapshot()) != expected_hash:
        raise RuntimeError('Configuration changed during precheck')
    try:
        router.set_description(target)
        if router.description() != target or not verify():
            raise RuntimeError('Postcheck failed')
        return {'status':'applied','before':expected_hash,'after':fingerprint(router.snapshot())}
    except Exception as error:
        try:
            router.set_description(old)
            if router.description() != old or fingerprint(router.snapshot()) != expected_hash:
                raise RuntimeError('Rollback verification failed')
        except Exception as rollback_error:
            raise RuntimeError('Rollback failed; manual intervention required') from rollback_error
        return {'status':'rolled_back','before':expected_hash,'after':fingerprint(router.snapshot()),'error':type(error).__name__}
