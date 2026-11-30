import unittest

from sinkhole_safety import validated_sinkhole_domains


class SinkholeSafetyTests(unittest.TestCase):
    def test_bare_tlds_and_special_use_names_are_rejected(self):
        self.assertEqual(validated_sinkhole_domains(
            ['com', 'net.', 'localhost', 'bad..label', '-bad.example', 'ads.example']),
            ['ads.example'])

    def test_entries_are_normalized_and_deduplicated(self):
        self.assertEqual(validated_sinkhole_domains(
            ['Ads.Example.', 'ads.example', 'cdn.ads.example']),
            ['ads.example', 'cdn.ads.example'])

