#!/usr/bin/env python3
"""
Auto Repair Demo - Demonstrates the automatic repair functionality
"""

import sys
import os

# Add src directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from main import SleepDiagnostics

def demo_auto_repair():
    """Demonstrate the auto repair functionality"""
    print("=== Sleep Diagnostics Auto Repair Demo ===\n")
    
    # Create diagnostics instance
    diag = SleepDiagnostics()
    
    # Step 1: Run diagnostics
    print("Step 1: Running system diagnostics...")
    issues = diag.run_diagnostics()
    
    if not issues:
        print("✅ No sleep issues detected! Your system appears to be configured correctly.")
        return
    
    # Step 2: Display found issues
    print(f"\n⚠️  Found {len(issues)} issue(s):")
    for i, issue in enumerate(issues, 1):
        print(f"\n{i}. {issue['description']}")
        print(f"   Type: {issue['type']}")
        if len(issue['details']) > 100:
            print(f"   Details: {issue['details'][:100]}...")
        else:
            print(f"   Details: {issue['details']}")
    
    # Step 3: Perform auto repair
    print(f"\n{'='*60}")
    print("Step 2: Performing automatic repairs...")
    print('='*60)
    
    repairs_count = diag.auto_repair()
    
    # Step 4: Show repair results
    print(f"\n🔧 Auto repair completed!")
    print(f"   Total repairs attempted: {repairs_count}")
    
    if diag.repairs:
        print(f"\n✅ Repairs performed:")
        for i, repair in enumerate(diag.repairs, 1):
            print(f"   {i}. {repair}")
    
    # Step 5: Generate final report
    print(f"\n{'='*60}")
    print("Step 3: Generating diagnostic report...")
    print('='*60)
    
    report = diag.generate_report()
    
    print(f"\n📊 Final Report Summary:")
    print(f"   • Issues found: {report['issues_found']}")
    print(f"   • Repairs attempted: {report['repairs_attempted']}")
    print(f"   • Report saved to: sleep_diagnostic_report.json")
    
    # Step 6: Recommendations
    print(f"\n{'='*60}")
    print("Recommendations:")
    print('='*60)
    
    if repairs_count > 0:
        print("✅ Automatic repairs have been applied to your system.")
        print("   Please restart your computer for all changes to take effect.")
        print("   After restart, test your sleep functionality.")
    
    if not diag.check_admin():
        print("⚠️  Some repairs may require administrator privileges.")
        print("   Consider running this tool as administrator for full functionality.")
    
    print("\n💡 Additional tips:")
    print("   • Close unnecessary applications before putting system to sleep")
    print("   • Check Windows Update for driver updates")
    print("   • Consider updating BIOS if sleep issues persist")
    
    return report

if __name__ == "__main__":
    demo_auto_repair()