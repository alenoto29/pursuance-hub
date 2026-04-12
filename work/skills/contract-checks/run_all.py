"""Run all contract checks. Exit 0 if all pass, exit 1 if any fail."""
import sys, importlib, os

os.chdir(os.path.dirname(__file__))

checks = [
    ("link_pool", "check_link_pool"),
    ("outreach_data", "check_outreach_data"),
    ("page_registry", "check_page_registry"),
    ("routing", "check_routing"),
]

failed = []
for label, module_name in checks:
    print(f"\n{'='*40}")
    print(f"  {label}")
    print(f"{'='*40}")
    mod = importlib.import_module(module_name)
    if not mod.check():
        failed.append(label)

print(f"\n{'='*40}")
if failed:
    print(f"FAILED: {', '.join(failed)}")
    sys.exit(1)
else:
    print("ALL CHECKS PASSED")
    sys.exit(0)
