import importlib.util
import unittest
import os
import tempfile
from unittest.mock import patch
from pathlib import Path

spec = importlib.util.spec_from_file_location('guard', Path(__file__).resolve().parents[1] / 'package/subscription_guard.py')
guard = importlib.util.module_from_spec(spec)
spec.loader.exec_module(guard)


class GuardTest(unittest.TestCase):
    def test_chatgpt_normalizes_and_merges_only_after_community_validates(self):
        with tempfile.TemporaryDirectory() as directory:
            supplement = Path(directory) / 'official.txt'
            supplement.write_bytes(b'chatgpt.com\ncdn.workos.com\n')
            with patch.object(guard, 'AI_SUPPLEMENT', supplement):
                raw, count = guard.chatgpt_domains(b'+.ChatGPT.com\n+.openai.com\ncdn.example.com\n+.chatgpt.com\n')
                self.assertEqual(count, 4)
                self.assertEqual(raw, b'chatgpt.com\nopenai.com\ncdn.example.com\ncdn.workos.com\n')
                for invalid in (b'', b'# empty', b'+.openai.com', b'<html>error</html>', b'chatgpt.com\nopenai.com\nregexp:test', b'chatgpt.com\nopenai.com\ninvalid_domain'):
                    with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                        guard.chatgpt_domains(invalid)

    def test_community_adapter_is_scoped_to_generated_chatgpt_rule(self):
        url = guard.AI_COMMUNITY_URL
        cfg = {'openwrt-addons': {'applications': {'chatgpt-enabled': True}}, 'stream-domain': [{'tag': 'ChatGPT', 'url': url}]}
        self.assertTrue(guard.is_chatgpt_community(cfg, url))
        cfg['openwrt-addons']['applications']['chatgpt-format'] = 'plain'
        self.assertFalse(guard.is_chatgpt_community(cfg, url))
        cfg['openwrt-addons']['applications']['chatgpt-format'] = 'metacubex'
        self.assertFalse(guard.is_chatgpt_community(cfg, 'https://example.com/another'))
        cfg['stream-domain'][0]['tag'] = 'gfw'
        self.assertFalse(guard.is_chatgpt_community(cfg, url))

    @unittest.skipIf(os.name == 'nt', 'Real flock requires Linux/OpenWrt')
    def test_canonical_run_locked_before_core_start(self):
        with tempfile.TemporaryDirectory() as directory, patch.object(guard, 'RUN_LOCK', Path(directory) / 'run.lock'):
            def work(*args):
                self.assertTrue(guard.running())
                with self.assertRaises(ValueError):
                    guard.run('/etc/ikuai-bypass/config.yml', [])
                return 0
            with patch.object(guard, '_run', side_effect=work):
                self.assertEqual(guard.run('/etc/ikuai-bypass/config.yml', []), 0)
            self.assertFalse(guard.running())

    def test_nonproduction_run_does_not_touch_production_lock(self):
        with tempfile.TemporaryDirectory() as directory, patch.object(guard, 'RUN_LOCK', Path(directory) / 'run.lock'), patch.object(guard, '_run', return_value=0):
            self.assertEqual(guard.run('/tmp/mock-config.yml', []), 0)
            self.assertFalse(guard.RUN_LOCK.exists())

    def test_invalid_lists(self):
        for value in (b'', b'# comment\n', b'<html>Error</html>', b'error message', b'good.example.com\n<html>bad</html>', b'\xff'):
            with self.subTest(value=value), self.assertRaises((ValueError, UnicodeError)):
                guard.validate(value, 'stream-domain')

    def test_domain_comments_and_duplicates(self):
        raw, count = guard.validate(b'\xef\xbb\xbf# title\ngoogle.com # comment\ngoogle.com\n*.whatsapp.net\n', 'stream-domain')
        self.assertEqual(raw, b'google.com\n*.whatsapp.net\n')
        self.assertEqual(count, 2)

    def test_address_families(self):
        data = b'10.0.0.0/8\n2001:db8::/32\n'
        self.assertEqual(guard.validate(data, 'ip-group')[0], b'10.0.0.0/8\n')
        self.assertEqual(guard.validate(data, 'ipv6-group')[0], b'2001:db8::/32\n')
        with self.assertRaises(ValueError):
            guard.validate(b'10.0.0.0/8', 'ipv6-group')

    def test_original_configuration_not_modified(self):
        cfg = {'stream-domain': [{'tag': 'gfw', 'url': 'https://example.com/list'}], 'proxy': {'mode': 'custom', 'url': 'http://proxy:8080'}}
        with guard.Guard(cfg) as instance:
            staged = instance.configuration()
            self.assertTrue(staged['stream-domain'][0]['url'].startswith('http://127.0.0.1:'))
            self.assertEqual(cfg['stream-domain'][0]['url'], 'https://example.com/list')
            self.assertEqual(instance.cfg['proxy'], cfg['proxy'])


if __name__ == '__main__':
    unittest.main()
