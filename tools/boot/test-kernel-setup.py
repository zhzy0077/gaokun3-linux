#!/usr/bin/env python3
"""Check boot defaults without touching the ESP or invoking dracut."""
from pathlib import Path
import runpy
import unittest

BOOT = Path(__file__).resolve().parent
boot_cmdline = runpy.run_path(str(BOOT / 'kernel-setup.py'))['boot_cmdline']
DSC = 'panel_himax_hx83121a.enable_dsc=1'


class PanelBootTests(unittest.TestCase):
    def test_live_and_installed_defaults(self):
        live = (BOOT / 'platform-cmdline').read_text()
        self.assertEqual(live.split().count(DSC), 1)
        for el2 in (False, True):
            for cmdline in (live, 'root=UUID=existing rw\n'):
                result = boot_cmdline(cmdline, el2)
                self.assertEqual(result.split().count(DSC), 1)
                self.assertEqual(boot_cmdline(result, el2), result)
                self.assertEqual('qcom_iris.firmware_direct=1' in result.split(), el2)

    def test_explicit_opt_out(self):
        for module in ('panel_himax_hx83121a', 'panel-himax-hx83121a'):
            option = module + '.enable_dsc=0'
            for el2 in (False, True):
                args = boot_cmdline('root=UUID=existing ' + option, el2).split()
                self.assertIn(option, args)
                self.assertNotIn(DSC, args)


if __name__ == '__main__':
    unittest.main()
