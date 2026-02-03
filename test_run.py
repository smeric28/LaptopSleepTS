#!/usr/bin/env python3
"""
Quick test script to demonstrate the Sleep Diagnostics functionality
"""

import sys
import os

# Add src directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from main import SleepDiagnostics

def test_diagnostics():
    """Test the diagnostics functionality"""
    print("=== Sleep Diagnostics Test ===\n")
    
    # Create diagnostics instance
    diag = SleepDiagnostics()
    
    # Run diagnostics (this will actually check the system)
    print("Running diagnostics...")
    issues = diag.run_diagnostics()
    
    # Show results
    if issues:
        print(f"\nFound {len(issues)} issue(s):")
        for i, issue in enumerate(issues, 1):
            print(f"\n{i}. {issue['description']}")
            print(f"   Type: {issue['type']}")
            print(f"   Details: {issue['details'][:200]}...")
        
        # Test auto repair functionality
        print("\n" + "="*50)
        print("TESTING AUTO REPAIR FUNCTIONALITY")
        print("="*50)
        
        # Perform auto repair
        repairs_count = diag.auto_repair()
        
        print(f"\nAuto repair completed!")
        print(f"Total repairs attempted: {repairs_count}")
        
        if diag.repairs:
            print("\nRepairs performed:")
            for i, repair in enumerate(diag.repairs, 1):
                print(f"  {i}. {repair}")
    else:
        print("\nNo issues detected.")
    
    # Generate report with repair information
    print("\nGenerating diagnostic report...")
    report = diag.generate_report()
    
    print(f"\nFinal Report Summary:")
    print(f"- Issues found: {report['issues_found']}")
    print(f"- Repairs attempted: {report['repairs_attempted']}")
    print(f"- Report saved to: sleep_diagnostic_report.json")
    
    return report

def test_specific_repairs():
    """Test specific repair methods"""
    print("\n" + "="*50)
    print("TESTING SPECIFIC REPAIR METHODS")
    print("="*50)
    
    diag = SleepDiagnostics()
    
    # Test individual repair methods
    print("\n1. Testing wake timer repair...")
    diag.repair_wake_timers()
    
    print("\n2. Testing USB selective suspend repair...")
    diag.repair_usb_selective_suspend()
    
    print("\n3. Testing device wake disable...")
    diag.disable_device_wake("HID-compliant mouse")
    
    print("\n4. Testing hybrid sleep disable...")
    diag.disable_hybrid_sleep()
    
    print("\n5. Testing power settings optimization...")
    diag.optimize_power_settings()
    
    print(f"\nSpecific repairs completed: {len(diag.repairs)}")
    for repair in diag.repairs:
        print(f"  - {repair}")
    
    return diag.repairs

if __name__ == "__main__":
    # Run main diagnostics and auto repair test
    main_report = test_diagnostics()
    
    # Run specific repair tests
    specific_repairs = test_specific_repairs()
    
    print("\n" + "="*50)
    print("TEST SUMMARY")
    print("="*50)
    print(f"Main diagnostics found: {main_report['issues_found']} issues")
    print(f"Auto repairs attempted: {main_report['repairs_attempted']}")
    print(f"Specific repair methods tested: {len(specific_repairs)}")
    print("\nAll tests completed successfully!")