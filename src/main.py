import subprocess
import ctypes
import sys
import json
from datetime import datetime
import winreg
import os

class SleepDiagnostics:
    def __init__(self):
        self.issues = []
        self.repairs = []
        
    def run_command(self, cmd):
        """Execute command and return output"""
        try:
            result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
            return result.stdout.strip()
        except Exception as e:
            return f"Error: {str(e)}"
    
    def check_admin(self):
        """Check if running with admin privileges"""
        try:
            return ctypes.windll.shell32.IsUserAnAdmin()
        except:
            return False
    
    def diagnose_power_requests(self):
        """Check what's preventing sleep"""
        print("Checking power requests...")
        output = self.run_command("powercfg /requests")
        
        if "DISPLAY:" in output or "SYSTEM:" in output or "AWAYMODE:" in output:
            self.issues.append({
                "type": "power_requests",
                "description": "Active power requests preventing sleep",
                "details": output
            })
        
        return output
    
    def diagnose_wake_timers(self):
        """Check for wake timers"""
        print("Checking wake timers...")
        output = self.run_command("powercfg /waketimers")
        
        if output and "There are no active wake timers" not in output:
            self.issues.append({
                "type": "wake_timers",
                "description": "Active wake timers found",
                "details": output
            })
        
        return output
    
    def diagnose_devices(self):
        """Check devices that can wake the system"""
        print("Checking wake-capable devices...")
        output = self.run_command("powercfg /devicequery wake_armed")
        
        if output:
            self.issues.append({
                "type": "wake_devices",
                "description": "Devices that can wake the system",
                "details": output
            })
        
        return output
    
    def check_sleep_states(self):
        """Check available sleep states"""
        print("Checking available sleep states...")
        output = self.run_command("powercfg /availablesleepstates")
        
        if "Standby (S3)" not in output and "Standby (S0 Low Power Idle)" not in output:
            self.issues.append({
                "type": "sleep_states",
                "description": "No sleep states available",
                "details": output
            })
        
        return output
    
    def check_hybrid_sleep(self):
        """Check hybrid sleep settings"""
        print("Checking hybrid sleep...")
        try:
            key = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, 
                               r"SYSTEM\CurrentControlSet\Control\Power")
            value, _ = winreg.QueryValueEx(key, "HibernateEnabled")
            winreg.CloseKey(key)
            
            if value == 1:
                self.issues.append({
                    "type": "hybrid_sleep",
                    "description": "Hybrid sleep/hibernation enabled",
                    "details": "May cause sleep issues on some systems"
                })
            return value
        except:
            return None
    
    def repair_wake_timers(self):
        """Disable wake timers in power plan"""
        print("Disabling wake timers...")
        schemes = self.run_command("powercfg /list")
        
        # Extract active scheme GUID
        for line in schemes.split('\n'):
            if '*' in line:
                guid = line.split()[3]
                # Disable wake timers for AC and DC
                self.run_command(f"powercfg /setacvalueindex {guid} 238c9fa8-0aad-41ed-83f4-97be242c8f20 bd3b718a-0680-4d9d-8ab2-e1d2b4ac806d 0")
                self.run_command(f"powercfg /setdcvalueindex {guid} 238c9fa8-0aad-41ed-83f4-97be242c8f20 bd3b718a-0680-4d9d-8ab2-e1d2b4ac806d 0")
                self.run_command(f"powercfg /setactive {guid}")
                self.repairs.append("Disabled wake timers in power plan")
                break
    
    def repair_usb_selective_suspend(self):
        """Disable USB selective suspend"""
        print("Disabling USB selective suspend...")
        schemes = self.run_command("powercfg /list")
        
        for line in schemes.split('\n'):
            if '*' in line:
                guid = line.split()[3]
                # Disable USB selective suspend
                self.run_command(f"powercfg /setacvalueindex {guid} 2a737441-1930-4402-8d77-b2bebba308a3 48e6b7a6-50f5-4782-a5d4-53bb8f07e226 0")
                self.run_command(f"powercfg /setdcvalueindex {guid} 2a737441-1930-4402-8d77-b2bebba308a3 48e6b7a6-50f5-4782-a5d4-53bb8f07e226 0")
                self.run_command(f"powercfg /setactive {guid}")
                self.repairs.append("Disabled USB selective suspend")
                break
    
    def disable_device_wake(self, device_name):
        """Disable wake capability for specific device"""
        print(f"Disabling wake for {device_name}...")
        result = self.run_command(f'powercfg /devicedisablewake "{device_name}"')
        if "successfully" in result.lower():
            self.repairs.append(f"Disabled wake for {device_name}")
        return result
    
    def reset_power_schemes(self):
        """Reset to default power schemes"""
        print("Resetting power schemes...")
        self.run_command("powercfg /restoredefaultschemes")
        self.repairs.append("Reset power schemes to defaults")
    
    def generate_report(self):
        """Generate diagnostic report"""
        report = {
            "timestamp": datetime.now().isoformat(),
            "issues_found": len(self.issues),
            "repairs_attempted": len(self.repairs),
            "issues": self.issues,
            "repairs": self.repairs
        }
        
        with open("sleep_diagnostic_report.json", "w") as f:
            json.dump(report, f, indent=2)
        
        return report
    
    def run_diagnostics(self):
        """Run all diagnostics"""
        print("Starting Windows Sleep Diagnostics...\n")
        
        if not self.check_admin():
            print("WARNING: Not running as administrator. Some features may not work.")
            print("Please run as administrator for full functionality.\n")
        
        self.diagnose_power_requests()
        self.diagnose_wake_timers()
        self.diagnose_devices()
        self.check_sleep_states()
        self.check_hybrid_sleep()
        
        return self.issues
    
    def auto_repair(self):
        """Attempt automatic repairs for common issues"""
        print("\nAttempting automatic repairs...\n")

        if not self.check_admin():
            print("WARNING: Administrator privileges required for repairs.")
            print("Some repairs may fail without admin rights.\n")

        # Always disable USB selective suspend as it's a common cause of issues
        self.repair_usb_selective_suspend()

        # Handle specific issue types
        for issue in self.issues:
            issue_type = issue["type"]

            if issue_type == "wake_timers":
                self.repair_wake_timers()

            elif issue_type == "wake_devices":
                # Parse device details and disable wake for problematic devices
                if "details" in issue:
                    devices = issue["details"].split('\n')
                    for device in devices:
                        device = device.strip()
                        if device:
                            # Disable wake for common problematic devices
                            if any(keyword in device.lower() for keyword in [
                                "mouse", "keyboard", "ethernet", "network", "wifi", "bluetooth",
                                "hid", "usb", "audio", "sound"
                            ]):
                                self.disable_device_wake(device)

            elif issue_type == "power_requests":
                print("Power requests detected - manual intervention may be required")
                print("Consider closing applications that prevent sleep")
                self.repairs.append("Identified active power requests (manual action needed)")

            elif issue_type == "hybrid_sleep":
                self.disable_hybrid_sleep()

            elif issue_type == "sleep_states":
                print("Sleep states unavailable - this may require BIOS/hardware changes")
                self.repairs.append("Sleep states issue identified (hardware/BIOS configuration needed)")

        # Additional general repairs
        self.optimize_power_settings()

        print(f"\nCompleted {len(self.repairs)} repair attempts.")
        return len(self.repairs)

    def disable_hybrid_sleep(self):
        """Disable hybrid sleep/hibernation"""
        print("Disabling hybrid sleep...")
        try:
            # Disable hibernation
            result = self.run_command("powercfg /hibernate off")
            if "successfully" in result.lower() or result == "":
                self.repairs.append("Disabled hibernation/hybrid sleep")

            # Also disable in power plan settings
            schemes = self.run_command("powercfg /list")
            for line in schemes.split('\n'):
                if '*' in line:
                    guid = line.split()[3]
                    # Disable hybrid sleep in power plan
                    self.run_command(f"powercfg /setacvalueindex {guid} 238c9fa8-0aad-41ed-83f4-97be242c8f20 94ac6d29-73ce-41a6-809f-6363ba21b47e 0")
                    self.run_command(f"powercfg /setdcvalueindex {guid} 238c9fa8-0aad-41ed-83f4-97be242c8f20 94ac6d29-73ce-41a6-809f-6363ba21b47e 0")
                    self.run_command(f"powercfg /setactive {guid}")
                    break
        except Exception as e:
            print(f"Error disabling hybrid sleep: {e}")

    def optimize_power_settings(self):
        """Apply additional power optimizations"""
        print("Applying power optimizations...")
        schemes = self.run_command("powercfg /list")

        for line in schemes.split('\n'):
            if '*' in line:
                guid = line.split()[3]

                # Disable "Allow wake timers"
                self.run_command(f"powercfg /setacvalueindex {guid} 238c9fa8-0aad-41ed-83f4-97be242c8f20 bd3b718a-0680-4d9d-8ab2-e1d2b4ac806d 0")
                self.run_command(f"powercfg /setdcvalueindex {guid} 238c9fa8-0aad-41ed-83f4-97be242c8f20 bd3b718a-0680-4d9d-8ab2-e1d2b4ac806d 0")

                # Set "Allow hybrid sleep" to disabled
                self.run_command(f"powercfg /setacvalueindex {guid} 238c9fa8-0aad-41ed-83f4-97be242c8f20 94ac6d29-73ce-41a6-809f-6363ba21b47e 0")
                self.run_command(f"powercfg /setdcvalueindex {guid} 238c9fa8-0aad-41ed-83f4-97be242c8f20 94ac6d29-73ce-41a6-809f-6363ba21b47e 0")

                # Apply settings
                self.run_command(f"powercfg /setactive {guid}")
                self.repairs.append("Optimized power plan settings")
                break

def main():
    diag = SleepDiagnostics()

    # Run diagnostics
    issues = diag.run_diagnostics()

    if issues:
        print(f"\nFound {len(issues)} issue(s):\n")
        for i, issue in enumerate(issues, 1):
            print(f"{i}. {issue['description']}")
            print(f"   Type: {issue['type']}")
            print(f"   Details: {issue['details'][:100]}...\n")

        # Ask for repair
        response = input("Attempt automatic repairs? (y/n): ")
        if response.lower() == 'y':
            print("\nStarting automatic repair process...")
            repairs_count = diag.auto_repair()

            if repairs_count > 0:
                print(f"\n✅ Auto repair completed! {repairs_count} repairs attempted.")
                print("\nRepairs performed:")
                for i, repair in enumerate(diag.repairs, 1):
                    print(f"  {i}. {repair}")
                print("\n💡 Please restart your computer for changes to take effect.")
            else:
                print("\n⚠️  No repairs could be performed automatically.")
        else:
            print("\nSkipping automatic repairs.")
    else:
        print("\n✅ No obvious sleep issues detected.")
        print("Your system appears to be configured correctly for sleep functionality.")

    # Generate report
    report = diag.generate_report()
    print(f"\n📊 Diagnostic report saved to: sleep_diagnostic_report.json")
    print(f"Issues found: {report['issues_found']}")
    print(f"Repairs attempted: {report['repairs_attempted']}")

    if not diag.check_admin():
        print("\n⚠️  Note: Some repairs may require administrator privileges.")
        print("Consider running as administrator for full functionality.")

if __name__ == "__main__":
    main()