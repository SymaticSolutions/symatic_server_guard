import importlib.machinery
import importlib.util
from pathlib import Path
import unittest
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]


def load_script(name):
    path = ROOT / name
    loader = importlib.machinery.SourceFileLoader(name, str(path))
    spec = importlib.util.spec_from_loader(name, loader)
    module = importlib.util.module_from_spec(spec)
    loader.exec_module(module)
    return module


guard = load_script("symatic_guard")
cpu_reaper = load_script("symatic_cpu_reaper")


class SymaticGuardTests(unittest.TestCase):
    def test_default_green_ip_list_has_no_host_specific_address(self):
        self.assertEqual(guard.DEFAULT_FLAGS["green_ips"], [])

    def test_normalizes_ipv4_mapped_ipv6(self):
        self.assertEqual(guard.normalize_ip("::ffff:192.0.2.10"), "192.0.2.10")

    def test_normalizes_scoped_ipv6_address(self):
        self.assertEqual(guard.normalize_ip("fe80::1%eth0"), "fe80::1")

    def test_green_cidr_matches_only_same_address_family(self):
        flags = {"green_cidrs": ["192.0.2.0/24"]}
        self.assertTrue(guard.ip_in_green_cidrs("192.0.2.5", flags))
        self.assertFalse(guard.ip_in_green_cidrs("198.51.100.5", flags))
        self.assertFalse(guard.ip_in_green_cidrs("2001:db8::5", flags))

    def test_manual_termination_refuses_current_session_pid(self):
        with (
            patch.object(guard, "_current_session_pids", return_value={1234}),
            patch.object(guard, "log_event"),
            patch.object(guard, "run_cmd") as run_cmd,
        ):
            self.assertFalse(guard.safe_terminate_pid("1234"))
        run_cmd.assert_not_called()


class CpuReaperTests(unittest.TestCase):
    def test_detects_fileless_executables(self):
        self.assertTrue(cpu_reaper.is_fileless_exe("/memfd:payload (deleted)"))
        self.assertFalse(cpu_reaper.is_fileless_exe("/usr/bin/python3"))

    def test_miner_signature_matching_is_case_insensitive(self):
        self.assertTrue(
            cpu_reaper.matches_miner_signature(
                "worker", "pool.XMRIG.example", "/tmp/worker", cpu_reaper.DEFAULT_CONFIG
            )
        )
        self.assertFalse(
            cpu_reaper.matches_miner_signature(
                "worker", "ordinary task", "/usr/bin/worker", cpu_reaper.DEFAULT_CONFIG
            )
        )


if __name__ == "__main__":
    unittest.main()
