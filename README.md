# fix-air-region

Bypass JetBrains Air IDE region restriction for China Mainland users.

## Problem

JetBrains Air (based on Fleet) has a **client-side hardcoded** region check. If the region preference is set to `china`, the app shows:

> Unfortunately, Air is not yet available in your region

and exits immediately. **This has nothing to do with network or proxy** — setting a US/Singapore proxy will not help because the check is purely based on a local preference value.

## How It Works

The region preference is stored in macOS Java Preferences at:

```
~/Library/Preferences/com.apple.java.util.prefs.plist
```

Key path: `/ → jetbrains/ → region/ → code`

The check lives in `OnboardingFlowKt$ChooseYourRegion$1` inside the `fleet.frontend.commander` JAR:

```kotlin
// Simplified logic
if (region == Regions.China) {
    push(AIR_IS_NOT_AVAILABLE)   // "not available in your region"
} else {
    push(ACCEPT_LICENSE_AGREEMENT) // normal flow
}
```

Valid region values: `not_set`, `africa`, `americas`, `apac`, `china`, `europe`

This script simply changes the value from `china` to `americas`.

## Usage

### Option 1: Run the Python script

```bash
python3 fix-air-region.py
```

Then restart JetBrains Air.

### Option 2: Claude Code skill

Copy the skill to your Claude Code skills directory:

```bash
mkdir -p ~/.claude/skills/fix-air-region
cp SKILL.md ~/.claude/skills/fix-air-region/
```

Then use `/fix-air-region` in Claude Code whenever you need to re-apply after an update.

### Option 3: One-liner

```bash
python3 -c "
import plistlib, os
p = os.path.expanduser('~/Library/Preferences/com.apple.java.util.prefs.plist')
d = plistlib.load(open(p,'rb'))
r = d.get('/',{})
jb = r.get('jetbrains/','')
jb = jb if isinstance(jb,dict) else {}
jb.setdefault('region/',{})['code'] = 'americas'
r['jetbrains/'] = jb
d['/'] = r
plistlib.dump(d, open(p,'wb'))
print('Done. Restart Air.')
"
```

## Verification

Check current region value:

```bash
defaults read com.apple.java.util.prefs 2>/dev/null | grep -A5 "jetbrains/"
```

Expected:

```
"jetbrains/" = {
    "region/" = {
        code = americas;
    };
};
```

## Notes

- **macOS only** — JetBrains Air currently only ships for macOS
- You may need to re-run this after updating Air, as the update might reset the preference
- If the onboarding region selector appears, choose any region **except** "China Mainland"

## License

MIT
