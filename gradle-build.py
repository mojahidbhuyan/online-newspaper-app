import os, subprocess
# Toolchain lives in ~/workspace (persistent) since /opt is ephemeral.
# Gradle fetches deps through the local unauthenticated forward proxy on
# 127.0.0.1:18080 (see ~/workspace/supplybazar-app/logs/localproxy.py),
# configured in the project's gradle.properties. Start the proxy first.
TC = "/home/hatch/workspace/android-toolchain"
env = dict(os.environ, JAVA_HOME=TC + "/jdk-21", ANDROID_HOME=TC + "/android-sdk",
           ANDROID_SDK_ROOT=TC + "/android-sdk",
           JAVA_OPTS="-Djava.net.preferIPv4Stack=true",
           _JAVA_OPTIONS="-Djava.net.preferIPv4Stack=true",
           GRADLE_OPTS="-Djava.net.preferIPv4Stack=true")
env.pop("JAVA_TOOL_OPTIONS", None)
env["PATH"] = TC + "/jdk-21/bin:" + TC + "/android-sdk/platform-tools:" + env["PATH"]
for v in ("https_proxy", "HTTPS_PROXY", "http_proxy", "HTTP_PROXY", "all_proxy", "ALL_PROXY"):
    env.pop(v, None)
args = [TC + "/gradle-8.11.1/bin/gradle", ":app:assembleDebug", "--max-workers=2"]
r = subprocess.run(args, cwd="/home/hatch/workspace/online-newspaper-app-apk/capacitor/android", env=env, timeout=1800)
print("GRADLE_RC=", r.returncode, flush=True)
