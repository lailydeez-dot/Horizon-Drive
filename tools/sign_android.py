#!/usr/bin/env python3
"""Package a verified Android APK. A private GitHub secret enables stable release signing."""
import os, pathlib, subprocess, tempfile, json, base64, shutil
root=pathlib.Path("source/android/app/build/outputs/apk")
sdk=pathlib.Path(os.environ["ANDROID_HOME"])/"build-tools/35.0.0"
signer=str(sdk/"apksigner")
bundle=os.environ.get("HORIZON_ANDROID_SIGNING","").strip()
apk=pathlib.Path("Horizon-Drive-Android.apk").resolve()
if bundle:
    # Never print the secret or private key. Do not put it in an artifact or cache.
    value=json.loads(bundle)
    pwd=value["password"];alias=value.get("alias","horizon")
    if not pwd or not alias:raise RuntimeError("Invalid signing configuration")
    print("::add-mask::"+pwd,flush=True)
    with tempfile.TemporaryDirectory(prefix="horizon-sign-",dir=os.environ.get("RUNNER_TEMP")) as d:
        key=pathlib.Path(d)/"horizon.p12";key.write_bytes(base64.b64decode(value["keystore"],validate=True));key.chmod(0o600)
        env=os.environ.copy();env.pop("HORIZON_ANDROID_SIGNING",None);env["HORIZON_KEY_PASSWORD"]=pwd
        unsigned=root/"release/app-release-unsigned.apk"
        if not unsigned.is_file():raise RuntimeError("Unsigned release APK missing")
        aligned=pathlib.Path(d)/"aligned.apk"
        subprocess.run([str(sdk/"zipalign"),"-f","-p","4",str(unsigned),str(aligned)],check=True)
        subprocess.run([signer,"sign","--ks",str(key),"--ks-type","PKCS12","--ks-key-alias",alias,"--ks-pass","env:HORIZON_KEY_PASSWORD","--key-pass","env:HORIZON_KEY_PASSWORD","--out",str(apk),str(aligned)],check=True,env=env)
    label="Horizon-Drive-Android"
    summary="Stable release signing enabled. Future updates must use this same private key."
else:
    shutil.copy2(root/"debug/app-debug.apk",apk)
    label="Horizon-Drive-Android-Debug"
    summary="Debug-signed test build only. A consistent Android update key has not been configured."
subprocess.run([signer,"verify","--verbose","--print-certs",str(apk)],check=True)
with open(os.environ["GITHUB_OUTPUT"],"a") as f:f.write("artifact_name="+label+"\n")
with open(os.environ["GITHUB_STEP_SUMMARY"],"a") as f:f.write("## Android signing\n"+summary+"\n")
print(summary)
