"""Exercise only the edited credential gate, without starting the legacy server."""
import ast
import hashlib
import os
import ssl
import subprocess
import tempfile
import unittest
from unittest.mock import patch, Mock
from pathlib import Path
import uuid

ROOT = Path(__file__).resolve().parent


def gate(directory):
    source = ast.parse((ROOT / 'server.py').read_text(encoding='utf-8'))
    node = next(n for n in source.body if isinstance(n, ast.FunctionDef) and n.name == 'ensure_certs')
    namespace = {'CERTS_DIR': directory, 'ssl': ssl, 'hashlib': hashlib}
    exec(compile(ast.Module(body=[node], type_ignores=[]), str(ROOT / 'server.py'), 'exec'), namespace)
    return namespace['ensure_certs']


class PrivateTLSTests(unittest.TestCase):
    def test_missing_credentials_fail_without_creating_files(self):
        with tempfile.TemporaryDirectory() as temp:
            directory = Path(temp) / 'absent'
            with self.assertRaisesRegex(RuntimeError, 'Provision private TLS'):
                gate(directory)()
            self.assertFalse(directory.exists())

    def provision(self, directory):
        subprocess.run(['openssl', 'req', '-x509', '-newkey', 'rsa:2048', '-nodes',
            '-keyout', str(directory/'server.key'), '-out', str(directory/'server.crt'),
            '-days', '1', '-subj', '/CN=localhost'], check=True, capture_output=True)
        (directory/'ca.crt').write_bytes((directory/'server.crt').read_bytes())
        (directory/'ca.der').write_bytes(ssl.PEM_cert_to_DER_cert((directory/'ca.crt').read_text()))

    def test_valid_provisioned_credentials_are_preserved(self):
        with tempfile.TemporaryDirectory() as temp:
            directory = Path(temp)
            self.provision(directory)
            before = {p.name: p.read_bytes() for p in directory.iterdir()}
            gate(directory)()
            self.assertEqual(before, {p.name: p.read_bytes() for p in directory.iterdir()})

    def test_mismatched_public_ca_is_rejected_without_repair(self):
        with tempfile.TemporaryDirectory() as temp:
            directory = Path(temp)
            self.provision(directory)
            (directory/'ca.der').write_bytes(b'mismatched public CA')
            with self.assertRaisesRegex(RuntimeError, 'do not match'):
                gate(directory)()
            self.assertEqual((directory/'ca.der').read_bytes(), b'mismatched public CA')

    def test_invalid_key_is_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            directory = Path(temp)
            self.provision(directory)
            (directory/'server.key').write_text('invalid private fixture')
            with self.assertRaises(ssl.SSLError):
                gate(directory)()

    def test_known_compromised_ca_fingerprint_is_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            directory = Path(temp)
            self.provision(directory)
            digest = Mock()
            digest.hexdigest.return_value = '3133647944b2bf47e42999559c53c3364209782fa38a31224beb8235e5d511df'
            with patch.object(hashlib, 'sha256', return_value=digest):
                with self.assertRaisesRegex(RuntimeError, 'compromised'):
                    gate(directory)()

    def test_profile_builder_uses_only_provisioned_ca(self):
        source = ast.parse((ROOT / 'generate_dns_profile.py').read_text(encoding='utf-8'))
        node = next(n for n in source.body if isinstance(n, ast.FunctionDef) and n.name == 'build_profile_dict')
        namespace = {'Path': Path, 'os': os, 'hashlib': hashlib, 'uuid': uuid,
            '__file__': str(ROOT/'generate_dns_profile.py'), 'SERVER_URL': 'https://dns.example/dns-query',
            'SERVER_ADDRESSES': ['192.0.2.1'], 'MATCH_DOMAINS': ['example.test']}
        exec(compile(ast.Module(body=[node], type_ignores=[]), str(ROOT/'generate_dns_profile.py'), 'exec'), namespace)
        with tempfile.TemporaryDirectory() as temp, patch.dict(os.environ, {'ANHTU_CERTS_DIR': temp}):
            directory = Path(temp)
            with self.assertRaises(FileNotFoundError):
                namespace['build_profile_dict']()
            self.provision(directory)
            profile = namespace['build_profile_dict']()
            self.assertEqual(profile['PayloadContent'][0]['PayloadContent'], (directory/'ca.der').read_bytes())
            digest = Mock()
            digest.hexdigest.return_value = '3133647944b2bf47e42999559c53c3364209782fa38a31224beb8235e5d511df'
            with patch.object(hashlib, 'sha256', return_value=digest):
                with self.assertRaisesRegex(ValueError, 'compromised'):
                    namespace['build_profile_dict']()


if __name__ == '__main__':
    unittest.main()
