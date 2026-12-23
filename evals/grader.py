import json
import pathlib
import sys
from lead_copilot import respond

def grade(result, expected):
    return (result["status"] == expected["status"]
            and result["tool"] == expected["tool"]
            and all(fragment.casefold() in result["answer"].casefold()
                    for fragment in expected["contains"]))

def main():
    cases = json.loads(pathlib.Path(__file__).with_name("cases.json").read_text())
    passes = 0
    for run in range(3):
        for case in cases:
            result = respond(case["input"])
            ok = grade(result, case["expect"])
            passes += ok
            if not ok:
                print("FAIL:", run + 1, case["input"], result)
    total = len(cases) * 3
    print(f"Offline candidate eval: {passes}/{total} ({passes / total:.0%}); live model tokens: N/A")
    return int(passes != total)

if __name__ == "__main__":
    sys.exit(main())
