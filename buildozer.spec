[app]

title = DayTracker
package.name = daytracker
package.domain = org.example

source.dir = .
source.include_exts = py,png,jpg,kv,atlas,json

version = 0.1

requirements = python3,kivy

orientation = portrait
fullscreen = 0

icon.filename = %(source.dir)s/icon.png

android.permissions =
android.api = 35
android.minapi = 21
android.ndk_api = 21
android.build_tools_version = 35.0.0
android.archs = arm64-v8a
android.accept_sdk_license = True

[buildozer]

log_level = 2
warn_on_root = 1
