import pytest
import sys
import os
from unittest.mock import patch, MagicMock, mock_open
import json

# Add src directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from main import SleepDiagnostics


class TestSleepDiagnostics:
    
    def setup_method(self):
        """Setup test instance"""
        self.diag = SleepDiagnostics()
    
    def test_init(self):
        """Test initialization"""
        assert self.diag.issues == []
        assert self.diag.repairs == []
    
    @patch('subprocess.run')
    def test_run_command_success(self, mock_run):
        """Test successful command execution"""
        mock_result = MagicMock()
        mock_result.stdout = "test output\n"
        mock_run.return_value = mock_result
        
        result = self.diag.run_command("test command")
        assert result == "test output"
        mock_run.assert_called_once_with("test command", shell=True, capture_output=True, text=True)
    
    @patch('subprocess.run')
    def test_run_command_error(self, mock_run):
        """Test command execution with error"""
        mock_run.side_effect = Exception("Command failed")
        
        result = self.diag.run_command("test command")
        assert "Error: Command failed" in result
    
    @patch('ctypes.windll.shell32.IsUserAnAdmin')
    def test_check_admin_true(self, mock_admin):
        """Test admin check returns True"""
        mock_admin.return_value = True
        assert self.diag.check_admin() is True
    
    @patch('ctypes.windll.shell32.IsUserAnAdmin')
    def test_check_admin_false(self, mock_admin):
        """Test admin check returns False"""
        mock_admin.return_value = False
        assert self.diag.check_admin() is False
    
    @patch('ctypes.windll.shell32.IsUserAnAdmin')
    def test_check_admin_exception(self, mock_admin):
        """Test admin check with exception"""
        mock_admin.side_effect = Exception("Access denied")
        assert self.diag.check_admin() is False
    
    @patch.object(SleepDiagnostics, 'run_command')
    def test_diagnose_power_requests_with_issues(self, mock_run_command):
        """Test power requests diagnosis with issues found"""
        mock_run_command.return_value = "DISPLAY: Some display request\nSYSTEM: Some system request"
        
        result = self.diag.diagnose_power_requests()
        
        assert len(self.diag.issues) == 1
        assert self.diag.issues[0]["type"] == "power_requests"
        assert "Active power requests preventing sleep" in self.diag.issues[0]["description"]
        assert result == "DISPLAY: Some display request\nSYSTEM: Some system request"
    
    @patch.object(SleepDiagnostics, 'run_command')
    def test_diagnose_power_requests_no_issues(self, mock_run_command):
        """Test power requests diagnosis with no issues"""
        mock_run_command.return_value = "No active requests"
        
        result = self.diag.diagnose_power_requests()
        
        assert len(self.diag.issues) == 0
        assert result == "No active requests"
    
    @patch.object(SleepDiagnostics, 'run_command')
    def test_diagnose_wake_timers_with_timers(self, mock_run_command):
        """Test wake timers diagnosis with active timers"""
        mock_run_command.return_value = "Timer [PROCESS] \\Device\\HarddiskVolume1\\Windows\\System32\\svchost.exe"
        
        result = self.diag.diagnose_wake_timers()
        
        assert len(self.diag.issues) == 1
        assert self.diag.issues[0]["type"] == "wake_timers"
        assert "Active wake timers found" in self.diag.issues[0]["description"]
    
    @patch.object(SleepDiagnostics, 'run_command')
    def test_diagnose_wake_timers_no_timers(self, mock_run_command):
        """Test wake timers diagnosis with no active timers"""
        mock_run_command.return_value = "There are no active wake timers in the system."
        
        result = self.diag.diagnose_wake_timers()
        
        assert len(self.diag.issues) == 0
    
    @patch.object(SleepDiagnostics, 'run_command')
    def test_diagnose_devices_with_devices(self, mock_run_command):
        """Test device diagnosis with wake-capable devices"""
        mock_run_command.return_value = "HID-compliant mouse\nUSB Root Hub"
        
        result = self.diag.diagnose_devices()
        
        assert len(self.diag.issues) == 1
        assert self.diag.issues[0]["type"] == "wake_devices"
        assert "Devices that can wake the system" in self.diag.issues[0]["description"]
    
    @patch.object(SleepDiagnostics, 'run_command')
    def test_check_sleep_states_no_states(self, mock_run_command):
        """Test sleep states check with no available states"""
        mock_run_command.return_value = "The following sleep states are not available on this system:"
        
        result = self.diag.check_sleep_states()
        
        assert len(self.diag.issues) == 1
        assert self.diag.issues[0]["type"] == "sleep_states"
        assert "No sleep states available" in self.diag.issues[0]["description"]
    
    @patch.object(SleepDiagnostics, 'run_command')
    def test_check_sleep_states_available(self, mock_run_command):
        """Test sleep states check with available states"""
        mock_run_command.return_value = "Standby (S3) is available"
        
        result = self.diag.check_sleep_states()
        
        assert len(self.diag.issues) == 0
    
    @patch('winreg.OpenKey')
    @patch('winreg.QueryValueEx')
    @patch('winreg.CloseKey')
    def test_check_hybrid_sleep_enabled(self, mock_close, mock_query, mock_open):
        """Test hybrid sleep check when enabled"""
        mock_query.return_value = (1, None)
        
        result = self.diag.check_hybrid_sleep()
        
        assert result == 1
        assert len(self.diag.issues) == 1
        assert self.diag.issues[0]["type"] == "hybrid_sleep"
    
    @patch('winreg.OpenKey')
    def test_check_hybrid_sleep_exception(self, mock_open):
        """Test hybrid sleep check with registry exception"""
        mock_open.side_effect = Exception("Registry error")
        
        result = self.diag.check_hybrid_sleep()
        
        assert result is None
        assert len(self.diag.issues) == 0
    
    @patch('builtins.open', new_callable=mock_open)
    @patch('json.dump')
    def test_generate_report(self, mock_json_dump, mock_file):
        """Test report generation"""
        self.diag.issues = [{"type": "test", "description": "test issue"}]
        self.diag.repairs = ["test repair"]
        
        report = self.diag.generate_report()
        
        assert report["issues_found"] == 1
        assert report["repairs_attempted"] == 1
        assert "timestamp" in report
        mock_file.assert_called_once_with("sleep_diagnostic_report.json", "w")
        mock_json_dump.assert_called_once()
    
    @patch.object(SleepDiagnostics, 'check_admin')
    @patch.object(SleepDiagnostics, 'diagnose_power_requests')
    @patch.object(SleepDiagnostics, 'diagnose_wake_timers')
    @patch.object(SleepDiagnostics, 'diagnose_devices')
    @patch.object(SleepDiagnostics, 'check_sleep_states')
    @patch.object(SleepDiagnostics, 'check_hybrid_sleep')
    def test_run_diagnostics(self, mock_hybrid, mock_states, mock_devices, 
                           mock_timers, mock_requests, mock_admin):
        """Test running all diagnostics"""
        mock_admin.return_value = True
        
        issues = self.diag.run_diagnostics()
        
        mock_admin.assert_called_once()
        mock_requests.assert_called_once()
        mock_timers.assert_called_once()
        mock_devices.assert_called_once()
        mock_states.assert_called_once()
        mock_hybrid.assert_called_once()
        assert issues == self.diag.issues
    
    @patch.object(SleepDiagnostics, 'repair_wake_timers')
    @patch.object(SleepDiagnostics, 'repair_usb_selective_suspend')
    def test_auto_repair_with_wake_timers(self, mock_usb_repair, mock_timer_repair):
        """Test auto repair with wake timer issues"""
        self.diag.issues = [{"type": "wake_timers", "description": "test"}]
        
        self.diag.auto_repair()
        
        mock_timer_repair.assert_called_once()
        mock_usb_repair.assert_called_once()
    
    @patch.object(SleepDiagnostics, 'disable_device_wake')
    @patch.object(SleepDiagnostics, 'repair_usb_selective_suspend')
    def test_auto_repair_with_wake_devices(self, mock_usb_repair, mock_device_disable):
        """Test auto repair with wake device issues"""
        self.diag.issues = [{
            "type": "wake_devices", 
            "description": "test",
            "details": "HID-compliant mouse\nUSB Ethernet adapter"
        }]
        
        self.diag.auto_repair()
        
        mock_usb_repair.assert_called_once()
        # Should call disable_device_wake for mouse and ethernet
        assert mock_device_disable.call_count == 2


if __name__ == "__main__":
    pytest.main([__file__])