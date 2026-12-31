#!/usr/bin/env python3
"""Update Android target SDK and modern fullscreen behavior without changing saved game data."""
from pathlib import Path
import re, sys
root=Path(sys.argv[1] if len(sys.argv)>1 else "source")/"android"
gradle=root/"app/build.gradle"
s=gradle.read_text(encoding="utf-8")
s,count=re.subn(r"\btargetSdk\s+\d+\b","targetSdk 35",s,count=1)
if count!=1 or not re.search(r"\bcompileSdk\s+35\b",s):
    raise RuntimeError("Unexpected Android SDK configuration")
gradle.write_text(s,encoding="utf-8")
activity=root/"app/src/main/java/com/horizondrive/mobile/MainActivity.java"
s=activity.read_text(encoding="utf-8")
s=s.replace("import android.os.Bundle;","import android.os.Bundle;\nimport android.os.Build;\nimport android.view.WindowInsets;\nimport android.view.WindowInsetsController;\nimport android.graphics.Insets;")
s=s.replace("        immersive();\n        WebView game", "        if (Build.VERSION.SDK_INT >= 30) getWindow().setDecorFitsSystemWindows(false);\n        immersive();\n        WebView game")
s=s.replace("        setContentView(game);","""        // Keep game controls clear of display cutouts in edge-to-edge mode.
        if (Build.VERSION.SDK_INT >= 30) {
            game.setOnApplyWindowInsetsListener((v, insets) -> {
                Insets safe = insets.getInsets(WindowInsets.Type.displayCutout());
                v.setPadding(safe.left, safe.top, safe.right, safe.bottom);
                return insets;
            });
        }
        setContentView(game);
        if (Build.VERSION.SDK_INT >= 30) game.requestApplyInsets();""")
old="    private void immersive() { getWindow().getDecorView().setSystemUiVisibility(5894); }"
if old not in s: raise RuntimeError("Unexpected activity fullscreen configuration")
s=s.replace(old,"""    private void immersive() {
        if (Build.VERSION.SDK_INT >= 30) {
            WindowInsetsController controller = getWindow().getInsetsController();
            if (controller != null) {
                controller.setSystemBarsBehavior(WindowInsetsController.BEHAVIOR_SHOW_TRANSIENT_BARS_BY_SWIPE);
                controller.hide(WindowInsets.Type.systemBars());
            }
        } else {
            getWindow().getDecorView().setSystemUiVisibility(5894);
        }
    }""")
activity.write_text(s,encoding="utf-8")
print("ANDROID_TARGET_SDK_35_CONFIGURED")
